# Execution checks

All 12 practicals executed successfully in the build environment. The API was additionally tested through a real localhost HTTP request.

- PASS `Practical_01_Find_S/find_s.py` (18 lines): Final FIND-S hypothesis: ['Sunny', 'Warm', '?', 'Strong', '?', '?']
- PASS `Practical_02a_Simple_Linear_Regression/simple_linear_regression.py` (25 lines): First prediction: 11.814
- PASS `Practical_02b_Multiple_Linear_Regression/multiple_linear_regression.py` (25 lines): First prediction: 10.16
- PASS `Practical_02c_Ridge_Regression/ridge_regression.py` (25 lines): First prediction: 10.164
- PASS `Practical_02d_Lasso_Regression/lasso_regression.py` (25 lines): First prediction: 10.264
- PASS `Practical_02e_ElasticNet_Regression/elasticnet_regression.py` (25 lines): First prediction: 10.223
- PASS `Practical_03a_Logistic_Regression/logistic_regression.py` (33 lines): ROC chart saved: roc_curve.png
- PASS `Practical_03b_KNN/knn_classifier.py` (23 lines): Accuracy: 0.933
- PASS `Practical_04_Naive_Bayes/naive_bayes.py` (16 lines): Sample classification: setosa
- PASS `Practical_05_Bayesian_Inference/bayesian_inference.py` (23 lines): Bayesian prediction: Yes
- PASS `Practical_06_GAN/gan_numpy.py` (36 lines): Generated samples: [4.6, 4.64, 4.48, 4.53, 4.56, 4.37, 4.76, 4.54, 4.45, 4.68]
- PASS `Practical_07_Prediction_API/train_model.py` (14 lines): Saved trained Iris classification model: iris_model.pkl
- PASS `Practical_07_Prediction_API/test_api.py` (27 lines): API integration test PASSED: {'prediction': 'setosa', 'class_id': 0}