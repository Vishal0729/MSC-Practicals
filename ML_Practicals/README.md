# Machine Learning Practical Programs

7 numbered practicals, with each subpart in its own folder (12 main programs).
All examples are rewritten and independent of the black book's broken code.

## Setup
Install Python 3.10+ and run `python -m pip install -r requirements.txt`.
From each practical folder, run `python <script_name>.py`.
Each script loads its own local CSV where required; no Google Colab needed.

## Programs
1. `Practical_01_Find_S/find_s.py` - FIND-S with local EnjoySport CSV.
2. `Practical_02a_Simple_Linear_Regression/simple_linear_regression.py` - single feature.
3. `Practical_02b_Multiple_Linear_Regression/multiple_linear_regression.py` - three features.
4. `Practical_02c_Ridge_Regression/ridge_regression.py` - Ridge.
5. `Practical_02d_Lasso_Regression/lasso_regression.py` - Lasso.
6. `Practical_02e_ElasticNet_Regression/elasticnet_regression.py` - ElasticNet.
7. `Practical_03a_Logistic_Regression/logistic_regression.py` - metrics and saved ROC PNG.
8. `Practical_03b_KNN/knn_classifier.py` - Iris CSV, correct/wrong per sample.
9. `Practical_04_Naive_Bayes/naive_bayes.py` - Gaussian Naive Bayes.
10. `Practical_05_Bayesian_Inference/bayesian_inference.py` - explicit Bayes posterior.
11. `Practical_06_GAN/gan_numpy.py` - educational minimal GAN with NumPy.
12. `Practical_07_Prediction_API/prediction_api.py` - HTTP model prediction.

## API practical
Run `python train_model.py` once if rebuilding the included trained model.
Run `python prediction_api.py` to start the local server.
POST JSON to `http://127.0.0.1:8000/predict`:
`{"features": [5.1, 3.5, 1.4, 0.2]}`
Run `python test_api.py` in another terminal for an automated HTTP test.
The server is intentionally bound to localhost for safe classroom use.

## Notes
- The GAN is a compact one-dimensional educational example: linear generator and
  logistic discriminator trained adversarially, not a production deep GAN.
- Regression CSVs are generated reproducibly and included in each relevant folder.
- Generated output files (ROC plot, GAN samples) appear alongside their scripts.
- No external dataset downloads or network access are required for execution.
