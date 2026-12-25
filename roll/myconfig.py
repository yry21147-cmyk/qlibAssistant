#  Copyright (c) Microsoft Corporation.
#  Licensed under the MIT License.

CSI300_MARKET = "csi300"
CSI100_MARKET = "csi100"

CSI300_BENCH = "SH000300"

DATASET_ALPHA158_CLASS = "Alpha158"
DATASET_ALPHA360_CLASS = "Alpha360"

###################################
# config
###################################

# Supported Models:
model_list = ["CatBoost", "KRNN","Sandwich","Linear","XGBoost","TFT","DoubleEnsemble","LightGBM"]


CATBOOST_MODEL = {
    "class": "CatBoostModel",
    "module_path": "qlib.contrib.model.catboost_model",
    "kwargs": {
        "loss": "RMSE",
        "learning_rate": 0.0421,
        "subsample": 0.8789,
        "max_depth": 6,
        "num_leaves": 100,
        "thread_count": 20, 
        "grow_policy": "Lossguide",
        "bootstrap_type": "MVS"
    }
}

KRNN_MODEL = {
   "class": "KRNN",
    "module_path": "qlib.contrib.model.pytorch_krnn",
    "kwargs": {
        "fea_dim": 6,
        "cnn_dim": 8,
        "cnn_kernel_size": 3,
        "rnn_dim": 8,
        "rnn_dups": 2,
        "rnn_layers": 2,
        "n_epochs": 200,
        "lr": 0.001,
        "early_stop": 20,
        "batch_size": 2000,
        "metric": "loss",
        "GPU": 0
    }
}

SANDWICH_MODEL = {
  "class": "Sandwich",
    "module_path": "qlib.contrib.model.pytorch_sandwich",
    "kwargs": {
        "fea_dim": 6,          # ⚠️ 注意：需修改为实际因子数量 (如 Alpha158 为 158)
        "cnn_dim_1": 16,
        "cnn_dim_2": 16,
        "cnn_kernel_size": 3,
        "rnn_dim_1": 8,
        "rnn_dim_2": 8,
        "rnn_dups": 2,
        "rnn_layers": 2,
        "n_epochs": 200,
        "lr": 0.001,
        "early_stop": 20,
        "batch_size": 2000,
        "metric": "loss",
        "GPU": 0               # GPU 索引，无显卡改为 -1
    }
}

LINEAR_MODEL = {
  "class": "LinearModel",
    "module_path": "qlib.contrib.model.linear",
    "kwargs": {
        "estimator": "ridge",  # 岭回归
        "alpha": 0.05
    }
}

XGBOOST_MODEL = {
 "class": "XGBModel",
    "module_path": "qlib.contrib.model.xgboost",
    "kwargs": {
        "eval_metric": "rmse",
        "colsample_bytree": 0.8879,
        "eta": 0.0421,
        "max_depth": 8,
        "n_estimators": 647,
        "subsample": 0.8789,
        "nthread": 20  # 建议根据你的 16 核硬件改为 16
    }
}

DOUBLE_ENSEMBLE_MODEL = {
 "class": "DEnsembleModel",
    "module_path": "qlib.contrib.model.double_ensemble",
    "kwargs": {
        # --- DoubleEnsemble 自身参数 ---
        "base_model": "gbm",      # 内部使用的基础模型类型
        "loss": "mse",            # 损失函数
        "num_models": 6,          # 集成中包含 6 个子模型
        "enable_sr": True,        # 启用子采样 (Sample Reuse)
        "enable_fs": True,        # 启用特征选择 (Feature Selection)
        "alpha1": 1,
        "alpha2": 1,
        "bins_sr": 10,
        "bins_fs": 5,
        "decay": 0.5,
        
        # ⚠️ 注意: sample_ratios 有5个, sub_weights 有6个
        "sample_ratios": [
            0.8,
            0.7,
            0.6,
            0.5,
            0.4
        ],
        "sub_weights": [
            1,
            0.2,
            0.2,
            0.2,
            0.2,
            0.2
        ],
        
        # --- 传递给内部 base_model (gbm) 的参数 ---
        "epochs": 136,
        "colsample_bytree": 0.8879,
        "learning_rate": 0.0421,
        "subsample": 0.8789,
        "lambda_l1": 205.6999,
        "lambda_l2": 580.9768,
        "max_depth": 8,
        "num_leaves": 210,
        "num_threads": 20, # 建议改为 16，匹配你的硬件
        "verbosity": -1
    }
}

GBDT_MODEL = {
    "class": "LGBModel",
    "module_path": "qlib.contrib.model.gbdt",
    "kwargs": {
        "loss": "mse",
        "colsample_bytree": 0.8879,
        "learning_rate": 0.0421,
        "subsample": 0.8789,
        "lambda_l1": 205.6999,
        "lambda_l2": 580.9768,
        "max_depth": 8,
        "num_leaves": 210,
        "num_threads": 20,
    },
}

TRANSFORMER_MODEL = {
    "class": "TransformerModel",
    "module_path": "qlib.contrib.model.pytorch_transformer",
    "kwargs": {
        "d_feat": 158,
        "d_model": 64,
        "batch_size": 2048,
        "nhead": 2,
        "num_layers": 2,
        "dropout": 0.1,
        "n_epochs": 100,
        "lr": 0.0001,
        "early_stop": 10,
        "loss": "mse",
        "optimizer": "adam",
        "reg": 1e-3,
        "GPU": 0,
    },
}

SA_RC = {
    "class": "SigAnaRecord",
    "module_path": "qlib.workflow.record_temp",
}


RECORD_CONFIG = [
    {
        "class": "SignalRecord",
        "module_path": "qlib.workflow.record_temp",
        "kwargs": {
            "dataset": "<DATASET>",
            "model": "<MODEL>",
        },
    },
    SA_RC,
]

def get_data_handler_config(
    start_time="2015-01-01",
    end_time="2026-12-31",
    fit_start_time=None, 
    fit_end_time=None,
    instruments=CSI300_MARKET,
    infer_processors=None,
    learn_processors=None,
):
    config = {
        "start_time": start_time,
        "end_time": end_time,
        "fit_start_time": fit_start_time,
        "fit_end_time": fit_end_time,
        "instruments": instruments,
    }
    if infer_processors:
        config["infer_processors"] = infer_processors
    if learn_processors:
        config["learn_processors"] = learn_processors
    return config

def get_dataset_config(
    dataset_class=DATASET_ALPHA158_CLASS,
    train=("2015-01-01", "2016-12-31"),
    valid=("2017-01-01", "2017-02-28"),
    test=("2017-03-01", "2026-12-31"),
    handler_kwargs=None,  # 建议默认值设为 None，避免可变参数陷阱
):
    # 1. 如果没传 handler_kwargs，给个默认字典
    if handler_kwargs is None:
        handler_kwargs = {"instruments": CSI300_MARKET}
    
    # 为了不修改外部传入的字典，建议 copy 一份
    kwargs = handler_kwargs.copy()

    # ================= 关键修改 =================
    # 手动把 train 的时间填进去，替换掉那个 "<...>" 占位符
    # train[0] 就是开始时间，train[1] 就是结束时间
    if "fit_start_time" not in kwargs:
        kwargs["fit_start_time"] = train[0]
    
    if "fit_end_time" not in kwargs:
        kwargs["fit_end_time"] = train[1]
    # ===========================================

    return {
        "class": "DatasetH",
        "module_path": "qlib.data.dataset",
        "kwargs": {
            "handler": {
                "class": dataset_class,
                "module_path": "qlib.contrib.data.handler",
                "kwargs": get_data_handler_config(**kwargs), # 使用 get_data_handler_config 处理 kwargs
            },
            "segments": {
                "train": train,
                "valid": valid,
                "test": test,
            },
        },
    }


def get_gbdt_task(dataset_kwargs={}, handler_kwargs={"instruments": CSI300_MARKET}):
    return {
        "model": GBDT_MODEL,
        "dataset": get_dataset_config(**dataset_kwargs, handler_kwargs=handler_kwargs),
        "record": RECORD_CONFIG,
    }


def get_record_lgb_config(dataset_kwargs={}, handler_kwargs={"instruments": CSI300_MARKET}):
    return {
        "model": {
            "class": "LGBModel",
            "module_path": "qlib.contrib.model.gbdt",
        },
        "dataset": get_dataset_config(**dataset_kwargs, handler_kwargs=handler_kwargs),
        "record": RECORD_CONFIG,
    }


def get_record_xgboost_config(dataset_kwargs={}, handler_kwargs={"instruments": CSI300_MARKET}):
    return {
        "model": {
            "class": "XGBModel",
            "module_path": "qlib.contrib.model.xgboost",
        },
        "dataset": get_dataset_config(**dataset_kwargs, handler_kwargs=handler_kwargs),
        "record": RECORD_CONFIG,
    }


CSI300_DATASET_CONFIG = get_dataset_config(handler_kwargs={"instruments": CSI300_MARKET})
CSI300_GBDT_TASK = get_gbdt_task(handler_kwargs={"instruments": CSI300_MARKET})

CSI100_RECORD_XGBOOST_TASK_CONFIG = get_record_xgboost_config(handler_kwargs={"instruments": CSI100_MARKET})
CSI100_RECORD_LGB_TASK_CONFIG = get_record_lgb_config(handler_kwargs={"instruments": CSI100_MARKET})
CSI300_RECORD_LGB_TASK_CONFIG = get_record_lgb_config(handler_kwargs={"instruments": CSI300_MARKET})


def get_model_config(model_name: str):
    if model_name == "XGBoost":
        return XGBOOST_MODEL
    elif model_name == "CatBoost":
        return CATBOOST_MODEL
    elif model_name == "KRNN":
        return KRNN_MODEL
    elif model_name == "Sandwich":
        return SANDWICH_MODEL
    elif model_name == "Linear":
        return LINEAR_MODEL
    elif model_name == "DoubleEnsemble":
        return DOUBLE_ENSEMBLE_MODEL
    elif model_name == "LightGBM":
        return GBDT_MODEL
    elif model_name == "TransformerModel":
        return TRANSFORMER_MODEL
    else:
        raise ValueError(f"Model {model_name} is not supported.")

def get_transformer_ts_model_config():
    """
    获取 Transformer 时序模型配置
    使用 pytorch_transformer_ts.py 作为模型
    """
    return {
        "class": "TransformerModel",
        "module_path": "qlib.contrib.model.pytorch_transformer_ts",
        "kwargs": {
            "seed": 0,
            "n_jobs": 20,
            "d_feat": 158,
            "d_model": 64,
            "batch_size": 2048,
            "nhead": 2,
            "num_layers": 2,
            "dropout": 0.1,
            "n_epochs": 100,
            "lr": 0.0001,
            "early_stop": 10,
            "loss": "mse",
            "optimizer": "adam",
            "reg": 1e-3,
            "GPU": 0,
        },
    }

def get_ts_dataset_config(
    dataset_class=DATASET_ALPHA158_CLASS,
    train=('2008-01-01', '2014-12-31'),
    valid=('2015-01-01', '2016-12-31'),
    test=('2017-01-01', '2020-08-01'),
    step_len=20,
    handler_kwargs=None,
):
    """
    为 Transformer 时序模型创建数据集配置
    使用 TSDatasetH 而不是 DatasetH
    """
    # 1. 如果没传 handler_kwargs，给个默认字典
    if handler_kwargs is None:
        handler_kwargs = {"instruments": CSI300_MARKET}
    
    # 为了不修改外部传入的字典，建议 copy 一份
    kwargs = handler_kwargs.copy()

    # 手动把 train 的时间填进去
    if "fit_start_time" not in kwargs:
        kwargs["fit_start_time"] = train[0]
    
    if "fit_end_time" not in kwargs:
        kwargs["fit_end_time"] = train[1]
    
    # 为 Transformer 模型添加特定的处理器
    if "infer_processors" not in kwargs:
        kwargs["infer_processors"] = [
            {'class': 'RobustZScoreNorm', 'kwargs': {'fields_group': 'feature', 'clip_outlier': True}},
            {'class': 'Fillna', 'kwargs': {'fields_group': 'feature'}}
        ]
    
    if "learn_processors" not in kwargs:
        kwargs["learn_processors"] = [
            {'class': 'CSRankNorm', 'kwargs': {'fields_group': 'label'}}
        ]
    
    return {
        "class": "TSDatasetH",
        "module_path": "qlib.data.dataset",
        "kwargs": {
            "step_len": step_len,
            "handler": {
                "class": dataset_class,
                "module_path": "qlib.contrib.data.handler",
                "kwargs": get_data_handler_config(**kwargs),
            },
            "segments": {
                "train": train,
                "valid": valid,
                "test": test,
            },
        },
    }

def get_transformer_ts_task_config(stock_pool=CSI300_MARKET):
    """
    获取 Transformer 时序模型的任务配置
    """
    handler_kwargs = {"instruments": stock_pool}
    
    return {
        "model": get_transformer_ts_model_config(),
        "dataset": get_ts_dataset_config(
            dataset_class=DATASET_ALPHA158_CLASS,
            train=('2008-01-01', '2014-12-31'),
            valid=('2015-01-01', '2016-12-31'),
            test=('2017-01-01', '2020-08-01'),
            step_len=20,
            handler_kwargs=handler_kwargs
        ),
        "record": RECORD_CONFIG,
    }

def get_my_config(model_name: str, dataset_name: str, stock_pool: str, infer_processors=None, learn_processors=None, use_ts_dataset=False, step_len=20):
    """
    获取模型配置
    
    Args:
        model_name: 模型名称
        dataset_name: 数据集名称
        stock_pool: 股票池
        infer_processors: 推理时的预处理器
        learn_processors: 训练时的预处理器
        use_ts_dataset: 是否使用时序数据集
        step_len: 时序数据集的步长
    
    Returns:
        完整的任务配置
    """
    handler_kwargs = {"instruments": stock_pool}
    if infer_processors:
        handler_kwargs["infer_processors"] = infer_processors
    if learn_processors:
        handler_kwargs["learn_processors"] = learn_processors
    
    # 根据是否使用时序数据集选择不同的配置函数
    if use_ts_dataset:
        dataset_config = get_ts_dataset_config(
            dataset_class=dataset_name,
            handler_kwargs=handler_kwargs,
            step_len=step_len
        )
    else:
        dataset_config = get_dataset_config(dataset_class=dataset_name, handler_kwargs=handler_kwargs)
    
    return {
        "model": get_model_config(model_name),
        "dataset": dataset_config,
        "record": RECORD_CONFIG,
    }

def get_my_config_with_fixed_segments(
    model_name: str, 
    dataset_name: str, 
    stock_pool: str, 
    train_segment,
    valid_segment,
    test_segment,
    infer_processors=None, 
    learn_processors=None,
    use_ts_dataset=False,
    step_len=20
):
    """
    创建固定时间段的配置，不使用滚动训练
    
    Args:
        model_name: 模型名称
        dataset_name: 数据集名称
        stock_pool: 股票池
        train_segment: 训练时间段，例如 ("2013-01-01", "2019-12-31")
        valid_segment: 验证时间段，例如 ("2020-01-01", "2022-12-31")
        test_segment: 测试时间段，例如 ("2023-01-01", "2026-12-31")
        infer_processors: 推理时的预处理器
        learn_processors: 训练时的预处理器
        use_ts_dataset: 是否使用时序数据集
        step_len: 时序数据集的步长
    
    Returns:
        完整的任务配置
    """
    handler_kwargs = {"instruments": stock_pool}
    if infer_processors:
        handler_kwargs["infer_processors"] = infer_processors
    if learn_processors:
        handler_kwargs["learn_processors"] = learn_processors
    
    # 根据是否使用时序数据集选择不同的配置函数
    if use_ts_dataset:
        dataset_config = get_ts_dataset_config(
            dataset_class=dataset_name,
            train=train_segment,
            valid=valid_segment,
            test=test_segment,
            step_len=step_len,
            handler_kwargs=handler_kwargs
        )
    else:
        dataset_config = get_dataset_config(
            dataset_class=dataset_name,
            train=train_segment,
            valid=valid_segment,
            test=test_segment,
            handler_kwargs=handler_kwargs
        )
    
    return {
        "model": get_model_config(model_name),
        "dataset": dataset_config,
        "record": RECORD_CONFIG,
    }