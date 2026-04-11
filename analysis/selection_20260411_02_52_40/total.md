# params 
 {'predict_dates': [{'start': '2026-04-10', 'end': '2026-04-10'}], 'provider_uri': '~/.qlib/qlib_data/cn_data/', 'uri_folder': '/root/autodl-fs/qlibAssistant/mlruns/', 'analysis_folder': '/root/autodl-fs/qlibAssistant/analysis/', 'pfx_name': 'p', 'sfx_name': 's', 'model_name': 'Linear', 'dataset_name': 'Alpha158', 'stock_pool': 'csi300', 'step': 60, 'rolling_type': 'expanding', 'model_filter': ['.*'], 'rec_filter': [{'ic': 0.001}, {'icir': 0.001}, {'rankic': 0.001}, {'rankicir': 0.001}]}



 # model info 

Experiment: EXP_LinearModel_Alpha158_csi300_custom_step0_s_20260411_02 528266007662178988 (Recorders: 5/5)

	Recorder: 14fa5764318d474081347f2970b256f7

		Model: {'id': '14fa5764318d474081347f2970b256f7', 'model': 'LinearModel', 'dataset': 'Alpha158', 'ic_info': {'IC': 0.009, 'ICIR': 0.075, 'Rank IC': 0.019, 'Rank ICIR': 0.158}, 'data_train_vec': ['2021-04-11', '2025-01-10'], 'train_time_vec': ['2026-04-11', '2026-04-11'], 'rank_icir': '0.158', 'weight': '0.200'}

	Recorder: 7ef61f548bd94e58bd08aa45f2b47d65

		Model: {'id': '7ef61f548bd94e58bd08aa45f2b47d65', 'model': 'LinearModel', 'dataset': 'Alpha158', 'ic_info': {'IC': 0.002, 'ICIR': 0.018, 'Rank IC': 0.019, 'Rank ICIR': 0.165}, 'data_train_vec': ['2022-04-11', '2025-04-10'], 'train_time_vec': ['2026-04-11', '2026-04-11'], 'rank_icir': '0.165', 'weight': '0.209'}

	Recorder: 800fae621e374b9b9ededbf3faccd93b

		Model: {'id': '800fae621e374b9b9ededbf3faccd93b', 'model': 'LinearModel', 'dataset': 'Alpha158', 'ic_info': {'IC': 0.015, 'ICIR': 0.112, 'Rank IC': 0.039, 'Rank ICIR': 0.325}, 'data_train_vec': ['2023-04-11', '2025-07-10'], 'train_time_vec': ['2026-04-11', '2026-04-11'], 'rank_icir': '0.325', 'weight': '0.411'}

	Recorder: 96e7763d7f7f474483063be6ce4ffce7

		Model: {'id': '96e7763d7f7f474483063be6ce4ffce7', 'model': 'LinearModel', 'dataset': 'Alpha158', 'ic_info': {'IC': 0.007, 'ICIR': 0.059, 'Rank IC': 0.012, 'Rank ICIR': 0.097}, 'data_train_vec': ['2024-04-11', '2025-10-10'], 'train_time_vec': ['2026-04-11', '2026-04-11'], 'rank_icir': '0.097', 'weight': '0.123'}

	Recorder: 2e0e9ed4946644c0a35373f37187312a

		Model: {'id': '2e0e9ed4946644c0a35373f37187312a', 'model': 'LinearModel', 'dataset': 'Alpha158', 'ic_info': {'IC': 0.015, 'ICIR': 0.108, 'Rank IC': 0.006, 'Rank ICIR': 0.046}, 'data_train_vec': ['2025-04-11', '2026-01-10'], 'train_time_vec': ['2026-04-11', '2026-04-11'], 'rank_icir': '0.046', 'weight': '0.058'}
