import copy
from loguru import logger
import sys
import qlib
from qlib.constant import REG_CN
from qlib.workflow import R
from qlib.config import C
from qlib.workflow.task.gen import RollingGen, task_generator
from qlib.workflow.task.manage import TaskManager, run_task
from qlib.workflow.task.collect import RecorderCollector
from qlib.model.ens.group import RollingGroup
from qlib.model.trainer import TrainerR, TrainerRM, task_train
from pathlib import Path
import os
from pprint import pprint
from datetime import datetime
import gc
import multiprocessing
from tqdm import tqdm
from functools import partialmethod
from utils import generate_qlib_segments, get_mlruns_dates, get_local_data_date

# 启用tqdm进度条
tqdm.__init__ = partialmethod(tqdm.__init__, disable=False)

from qlib.workflow.task.gen import handler_mod as default_handler_mod


def _train_worker(task, exp_name):
    """
    这是子进程实际执行的函数。
    """
    try:
        # 打印 PID 方便观察
        logger.info(f"🔵 [子进程 PID: {os.getpid()}] 开始训练...", flush=True)

        # 实例化 Trainer 并开始训练
        trainer = TrainerR(experiment_name=exp_name)
        trainer.train(task)

        logger.info(f"🟢 [子进程 PID: {os.getpid()}] 训练完成，准备释放内存。", flush=True)
        os._exit(0)  # 确保子进程正常退出，exitcode 0
    except Exception as e:
        # 捕获异常打印出来，并再次抛出以确保 exitcode 非 0
        logger.info(f"🔴 [子进程 PID: {os.getpid()}] 训练出错: {e}", flush=True)
        raise e

def run_train_blocking(task, exp_name):
    """
    主进程调用的函数。
    功能：启动子进程 -> 阻塞等待 -> 返回结果
    """
    # 1. 创建子进程，目标是上面的 _train_worker 函数
    p = multiprocessing.Process(target=_train_worker, args=(task, exp_name))

    # 2. 启动子进程
    p.start()

    # 3. 【关键】阻塞主进程，直到子进程结束
    # 此时主进程什么都不干，内存也不会增加，静静等待子进程销毁
    p.join()

    logger.info(f"子进程 PID: {p.pid} 已结束，退出代码: {p.exitcode}")
    # 4. 判断子进程是正常结束还是报错挂了
    if p.exitcode == 0:
        return True  # 成功
    else:
        logger.info(f"⚠️ 任务失败，子进程退出代码: {p.exitcode}")
        return False # 失败


def my_enhanced_handler_mod(task, rg):
    # 1. 先调用官方自带的逻辑，帮你处理 end_time 不够长的问题
    default_handler_mod(task, rg)

    # 2. 再加上你自己的逻辑，修复 fit_start_time 的占位符问题
    # 获取当前滚动后的 train 时间段
    train_start, train_end = task["dataset"]["kwargs"]["segments"]["train"]

    # 获取 handler 配置
    h_kwargs = task["dataset"]["kwargs"]["handler"]["kwargs"]

    # 强制覆盖为真实日期
    h_kwargs["fit_start_time"] = train_start
    h_kwargs["fit_end_time"] = train_end

class TrainCLI:
    """
    [子模块] 训练引擎: 负责滚动训练 (Rolling)
    """
    def __init__(
        self,
        step = 40,
        region=REG_CN,
        **kwargs
    ):
        uri_folder = kwargs["uri_folder"]
        provider_uri = kwargs["provider_uri"]
        self.step = step
        self.kwargs = kwargs
        exp_manager = C["exp_manager"]
        exp_manager["kwargs"]["uri"] = "file:" + str(Path(uri_folder).expanduser())
        # 正确处理 provider_uri 路径
        provider_uri = str(Path(provider_uri).expanduser())
        logger.info(f"Experiment uri: {exp_manager['kwargs']['uri']}")
        logger.info(f"Provider uri: {provider_uri}")
        qlib.init(provider_uri=provider_uri, region=region, exp_manager=exp_manager)
        
        # 直接从配置中获取task配置
        self.task_config = kwargs.get("task", {})
        if not self.task_config:
            logger.error("配置文件中缺少task配置")
            raise ValueError("配置文件中缺少task配置")
        
        # 处理 rolling_type
        rolling_type = kwargs.get("rolling_type", "expanding")
        self.is_finetune_mode = rolling_type.endswith("_finetune")
        
        if self.is_finetune_mode:
            base_rolling_type = rolling_type[:-9]  # 去掉 "_finetune"
        else:
            base_rolling_type = rolling_type
        
        # 只有在 rolling_type 不为 none 或 None 时才创建 RollingGen
        if base_rolling_type not in ["none", None]:
            self.rolling_gen = RollingGen(step=step, rtype=base_rolling_type, ds_extra_mod_func=my_enhanced_handler_mod)
        else:
            self.rolling_gen = None

    def start(self):
        """开始自动滚动训练"""
        rolling_type = self.kwargs.get("rolling_type", "expanding")
        print(f"rolling_type: {rolling_type}")
        
        # 如果 rolling_type 为 none 或 None，使用固定时间段训练
        if rolling_type in ["none", None]:
            self.start_fixed()
        else:
            logger.info(f"启动滚动训练... step={self.step}")
            tasks = self.gen()
            
            if self.is_finetune_mode:
                logger.info(f"使用 Fine-Tune 模式（{rolling_type}）")
                self.task_training_with_finetune(tasks)
            else:
                logger.info(f"使用标准训练模式（{rolling_type}）")
                self.task_training(tasks)

    def gen(self):
        print("========== task_generating ==========")

        train_start = self.kwargs.get("train_start", "2013-01-01")
        train_end = self.kwargs.get("train_end", "2019-12-31")
        valid_start = self.kwargs.get("valid_start", "2020-01-01")
        valid_end = self.kwargs.get("valid_end", "2022-12-31")
        test_start = self.kwargs.get("test_start", "2023-01-01")
        test_end = self.kwargs.get("test_end", "2026-12-31")
        
        logger.info(f"训练集: {train_start} 到 {train_end}")
        logger.info(f"验证集: {valid_start} 到 {valid_end}")
        logger.info(f"测试集: {test_start} 到 {test_end}")
        
        # 使用配置文件中的task配置，并更新时间段
        task_config = copy.deepcopy(self.task_config)
        task_config["dataset"]["kwargs"]["segments"] = {
            "train": [train_start, train_end],
            "valid": [valid_start, valid_end],
            "test": [test_start, test_end]
        }
        
        # 更新handler的时间范围
        if "handler" in task_config["dataset"]["kwargs"]:
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["start_time"] = train_start
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["end_time"] = test_end
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["fit_start_time"] = train_start
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["fit_end_time"] = train_end


        tasks = task_generator(
            tasks=task_config,
            generators=self.rolling_gen,  # generate different date segments
        )
        pprint(tasks)
        return tasks

    def task_training(self, tasks):
        print("========== task_training ==========")
        task = tasks[0]
        model_class = task["model"]["class"]
        data_set = task["dataset"]["kwargs"]["handler"]["class"]

        now = datetime.now()
        time_str = now.strftime("%Y%m%d_%H")

        pfx_name = self.kwargs['pfx_name']
        sfx_name = self.kwargs['sfx_name']
        stock_pool =  task["dataset"]['kwargs']['handler']['kwargs']['instruments']
        step = self.step
        rolling_type = self.kwargs["rolling_type"]
        if rolling_type == "custom":
            step = "0"

        exp_name = f"{pfx_name}_{model_class}_{data_set}_{stock_pool}_{rolling_type}_step{step}_{sfx_name}_{time_str}"
        print(f"Experiment name: {exp_name}")


        ## 断点续训功能
        exps = R.list_experiments()
        for name in exps:
            if name.rsplit('_', 2)[0] == exp_name.rsplit('_', 2)[0]:
                exp_name = name

        logger.info(f"Using experiment name: {exp_name}")

        exp = R.get_exp(experiment_name=exp_name)
        exp_train_time_segs_list = []
        for rid in exp.list_recorders():
            rec = exp.get_recorder(recorder_id=rid)
            if not rec.list_artifacts():
                continue
            lista = rec.list_artifacts()
            if "params.pkl" not in lista or "sig_analysis" not in lista:
                continue

            task = rec.load_object("task")
            train_time_seg = task["dataset"]["kwargs"]["segments"]["train"]
            exp_train_time_segs_list.append(train_time_seg)

        print(f"Already trained time segments in experiment: {len(exp_train_time_segs_list)}")

        for idx, task in enumerate(tasks):
            logger.info(f"----- Training task {idx + 1}/{len(tasks)} -----")
            train_time_seg = task["dataset"]["kwargs"]["segments"]["train"]
            print(f"Train time segment: {train_time_seg}")

            if train_time_seg in exp_train_time_segs_list:
                logger.info(f"Skipping training for segment {train_time_seg} as it already exists in the experiment.")
                continue

            run_train_blocking(task, exp_name)
            gc.collect()

    def task_training_with_finetune(self, tasks):
        """
        支持 Fine-Tune 的滚动训练方法（新增，不影响原有逻辑）
        """
        print("========== task_training (Fine-Tune 模式) ==========")
        task = tasks[0]
        model_class = task["model"]["class"]
        data_set = task["dataset"]["kwargs"]["handler"]["class"]

        now = datetime.now()
        time_str = now.strftime("%Y%m%d_%H")

        pfx_name = self.kwargs['pfx_name']
        sfx_name = self.kwargs['sfx_name']
        stock_pool =  task["dataset"]['kwargs']['handler']['kwargs']['instruments']
        step = self.step
        rolling_type = self.kwargs["rolling_type"]
        if rolling_type == "custom":
            step = "0"

        exp_name = f"{pfx_name}_{model_class}_{data_set}_{stock_pool}_{rolling_type}_step{step}_{sfx_name}_{time_str}"
        print(f"Experiment name: {exp_name}")

        # 断点续训功能
        exps = R.list_experiments()
        for name in exps:
            if name.rsplit('_', 2)[0] == exp_name.rsplit('_', 2)[0]:
                exp_name = name

        logger.info(f"Using experiment name: {exp_name}")

        exp = R.get_exp(experiment_name=exp_name)
        exp_train_time_segs_list = []
        trained_models = {}
        
        for rid in exp.list_recorders():
            rec = exp.get_recorder(recorder_id=rid)
            if not rec.list_artifacts():
                continue
            lista = rec.list_artifacts()
            if "params.pkl" not in lista or "sig_analysis" not in lista:
                continue

            task = rec.load_object("task")
            train_time_seg = task["dataset"]["kwargs"]["segments"]["train"]
            exp_train_time_segs_list.append(train_time_seg)
            
            # 加载已训练的模型
            try:
                model = rec.load_object("params.pkl")
                trained_models[train_time_seg] = model
            except Exception as e:
                logger.warning(f"无法加载模型 {train_time_seg}: {e}")

        print(f"Already trained time segments in experiment: {len(exp_train_time_segs_list)}")
        print(f"已训练的时间段列表: {exp_train_time_segs_list}")

        prev_model = None

        for idx, task in enumerate(tasks):
            logger.info(f"----- Training task {idx + 1}/{len(tasks)} -----")
            train_time_seg = task["dataset"]["kwargs"]["segments"]["train"]
            print(f"当前任务的时间段: {train_time_seg}")
            print(f"是否在已训练列表中: {train_time_seg in exp_train_time_segs_list}")

            if train_time_seg in exp_train_time_segs_list:
                logger.info(f"Skipping training for segment {train_time_seg} as it already exists in the experiment.")
                if train_time_seg in trained_models:
                    prev_model = trained_models[train_time_seg]
                continue

            # 训练任务
            try:
                rec, model = task_train_with_finetune(
                    task, 
                    exp_name, 
                    prev_model=prev_model
                )
                prev_model = model
                logger.info(f"✓ 任务 {idx + 1} 训练完成")
            except Exception as e:
                logger.error(f"✗ 任务 {idx + 1} 训练失败: {e}")
                raise
            gc.collect()

    def start_custom(self):
        rolling_type = self.kwargs.get("rolling_type", "custom")
        is_finetune_mode = rolling_type.endswith("_finetune")
        
        if is_finetune_mode:
            self.kwargs["rolling_type"] = "custom_finetune"
        else:
            self.kwargs["rolling_type"] = "custom"
            
        tasks = []
        for i in range(1, 6):
            segments = generate_qlib_segments(months_total=12 * i)
            _task = copy.deepcopy(self.task_config)
            _task["dataset"]["kwargs"]["segments"] = segments
            
            # 更新handler的时间范围
            if "handler" in _task["dataset"]["kwargs"]:
                train_start, train_end = segments["train"]
                test_start, test_end = segments["test"]
                _task["dataset"]["kwargs"]["handler"]["kwargs"]["start_time"] = train_start
                _task["dataset"]["kwargs"]["handler"]["kwargs"]["end_time"] = test_end
                _task["dataset"]["kwargs"]["handler"]["kwargs"]["fit_start_time"] = train_start
                _task["dataset"]["kwargs"]["handler"]["kwargs"]["fit_end_time"] = train_end
            
            tasks.append(_task)
        
        if is_finetune_mode:
            self.task_training_with_finetune(tasks)
        else:
            self.task_training(tasks)
    
    def start_fixed(self):
        """
        使用固定时间段进行训练，不使用滚动训练
        """
        logger.info("启动固定时间段训练...")
        
        # 从配置中读取时间段
        train_start = self.kwargs.get("train_start", "2013-01-01")
        train_end = self.kwargs.get("train_end", "2019-12-31")
        valid_start = self.kwargs.get("valid_start", "2020-01-01")
        valid_end = self.kwargs.get("valid_end", "2022-12-31")
        test_start = self.kwargs.get("test_start", "2023-01-01")
        test_end = self.kwargs.get("test_end", "2026-12-31")
        
        logger.info(f"训练集: {train_start} 到 {train_end}")
        logger.info(f"验证集: {valid_start} 到 {valid_end}")
        logger.info(f"测试集: {test_start} 到 {test_end}")
        
        # 使用配置文件中的task配置，并更新时间段
        task_config = copy.deepcopy(self.task_config)
        task_config["dataset"]["kwargs"]["segments"] = {
            "train": [train_start, train_end],
            "valid": [valid_start, valid_end],
            "test": [test_start, test_end]
        }
        
        # 更新handler的时间范围
        if "handler" in task_config["dataset"]["kwargs"]:
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["start_time"] = train_start
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["end_time"] = test_end
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["fit_start_time"] = train_start
            task_config["dataset"]["kwargs"]["handler"]["kwargs"]["fit_end_time"] = train_end
        
        # 创建实验名称
        now = datetime.now()
        time_str = now.strftime("%Y%m%d_%H")
        pfx_name = self.kwargs['pfx_name']
        sfx_name = self.kwargs['sfx_name']
        model_class = task_config["model"]["class"]
        data_set = task_config["dataset"]["kwargs"]["handler"]["class"]
        stock_pool = task_config["dataset"]['kwargs']['handler']['kwargs']['instruments']
        
        exp_name = f"{pfx_name}_{model_class}_{data_set}_{stock_pool}_fixed_{sfx_name}_{time_str}"
        logger.info(f"Experiment name: {exp_name}")
        
        # 执行训练
        self.trainer = TrainerR(experiment_name=exp_name)
        logger.info("开始训练...")
        self.trainer.train(task_config)
        logger.info("训练完成！")
    
    def need_train(self):
        mlruns_dates = get_mlruns_dates()
        print(f"mlruns_dates: {mlruns_dates}")
        local_data_date = get_local_data_date(self.kwargs['provider_uri'])
        print(f"local_data_date: {local_data_date}")
    
        max_mlruns_date = max(mlruns_dates)
        
        return max_mlruns_date < local_data_date


# ============================================
# 以下是新增的 Fine-Tune 相关函数（独立，不影响原有逻辑）
# ============================================

def task_train_with_finetune(task_config: dict, experiment_name: str, recorder_name: str = None, prev_model=None, **kwargs):
    """
    支持 fine-tune 的任务训练函数（新增，独立）
    """
    import socket
    from qlib.config import C
    from qlib.data.dataset import Dataset
    from qlib.data.dataset.weight import Reweighter
    from qlib.model.base import Model, ModelFT
    from qlib.utils import (
        auto_filter_kwargs,
        fill_placeholder,
        flatten_dict,
        init_instance_by_config,
    )
    from qlib.workflow import R
    from qlib.workflow.recorder import Recorder

    # 先结束任何可能存在的活动 run
    try:
        import mlflow
        mlflow.end_run()
        logger.info("已结束之前的活动 run")
    except Exception:
        pass
    
    with R.start(experiment_name=experiment_name, recorder_name=recorder_name):
        rec = R.get_recorder()
        R.log_params(**flatten_dict(task_config))
        R.save_objects(**{"task": task_config})
        R.set_tags(**{"hostname": socket.gethostname()})
        
        model: Model = init_instance_by_config(task_config["model"], accept_types=Model)
        dataset: Dataset = init_instance_by_config(task_config["dataset"], accept_types=Dataset)
        reweighter: Reweighter = task_config.get("reweighter", None)
        
        use_finetune = False
        
        if prev_model is not None and isinstance(prev_model, ModelFT):
            try:
                model.model.load_state_dict(prev_model.model.state_dict())
                model.fitted = prev_model.fitted
                model.train_optimizer.load_state_dict(prev_model.train_optimizer.state_dict())
                use_finetune = True
                logger.info("✓ 使用上一个模型进行 fine-tune")
            except Exception as e:
                logger.warning(f"无法使用 fine-tune 失败，将从头训练: {e}")
                use_finetune = False
        
        if use_finetune:
            auto_filter_kwargs(model.finetune)(dataset, reweighter=reweighter)
        else:
            auto_filter_kwargs(model.fit)(dataset, reweighter=reweighter)
        
        R.save_objects(**{"params.pkl": model})
        dataset.config(dump_all=False, recursive=True)
        R.save_objects(**{"dataset": dataset})
        placehorder_value = {"<MODEL>": model, "<DATASET>": dataset}
        task_config = fill_placeholder(task_config, placehorder_value)
        records = task_config.get("record", [])
        if isinstance(records, dict):
            records = [records]
        for record in records:
            r = init_instance_by_config(
                record,
                recorder=rec,
                default_module="qlib.workflow.record_temp",
                try_kwargs={"model": model, "dataset": dataset},
            )
            r.generate()
        return rec, model


