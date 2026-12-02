# Advanced Artificial Intelligence – Practicals (M.Sc. IT Part 2)

Vishal Shivpujan Maurya – rewritten, runnable programs for all 10 journal practicals.
Every program uses **relative paths** (no `C:\Users\...`), so the whole folder can be copied anywhere.

## Setup (once)

```bash
python -m venv venv
venv\Scripts\activate            # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
```
Python 3.10 – 3.12 recommended (TensorFlow does not yet support every new Python version).
Run each program **from inside its own folder**, e.g. `cd Practical_07_Reinforcement_Learning`.

## Folder / file list

| No. | Folder | Program file(s) | Resources included |
|---|---|---|---|
| 1a | Practical_01_CNN_and_RNN | Practical_1a_CNN_Image_Classification.py | data/mnist_5k_offline.npz |
| 1b | Practical_01_CNN_and_RNN | Practical_1b_RNN_LSTM_Sentiment.py | data/sample_reviews.csv |
| 2 | Practical_02_NLP_Sentiment_Analysis | Practical_2_NLP_Sentiment_Analysis.py | data/sample_reviews.csv |
| 3 | Practical_03_Transformer_Chatbot | Practical_3_Transformer_Chatbot.py | – (model auto-downloads) |
| 4 | Practical_04_Recommendation_System | Practical_4_Recommendation_System.py | data/sample_ratings.csv, data/sample_movies.csv |
| 5 | Practical_05_Object_Detection | Practical_5_Object_Detection.py, download_model.py | data/mscoco_label_map.pbtxt, images/street_scene.jpg |
| 6 | Practical_06_GAN_TensorFlow | Practical_6_GAN_Realistic_Images.py | data/mnist_5k_offline.npz |
| 7 | Practical_07_Reinforcement_Learning | Practical_7_Reinforcement_Learning.py | – |
| 8 | Practical_08_Text_Generation_GPT2 | Practical_8_Text_Generation_GPT2.py | data/corpus_moral_stories.txt |
| 9 | Practical_09_GAN_PyTorch | Practical_9_GAN_PyTorch_Image_Generation.py | data/mnist_5k_offline.npz |
| 10a | Practical_10_Hyperparameter_Optimization | Practical_10a_Evolutionary_Algorithm_Tuning.py | – (sklearn built-in data) |
| 10b | Practical_10_Hyperparameter_Optimization | Practical_10b_Bayesian_Optimization_Tuning.py | – (sklearn built-in data) |

## Auto-downloads on first run (needs internet once)

| Practical | What is downloaded | Fallback if offline |
|---|---|---|
| 1a, 6 | Full MNIST (Keras) | bundled 5,000-image MNIST sample |
| 9 | Full MNIST (torchvision) | bundled 5,000-image MNIST sample |
| 1b | IMDB reviews (Keras) | bundled sample_reviews.csv |
| 2 | NLTK movie_reviews, stopwords, wordnet | bundled sample_reviews.csv |
| 3 | microsoft/DialoGPT-small (~350 MB) | – |
| 4 | MovieLens 100K (~5 MB) | bundled sample_ratings.csv |
| 5 | SSD MobileNet V2 COCO model (~180 MB tar) | manual download link printed |
| 8 | GPT-2 (~500 MB) | – |

`sample_reviews.csv` and `sample_ratings.csv` are small practice datasets made for offline runs; use the real datasets for journal output.

## Quick-run options
Most programs accept `--epochs N` for a faster demo, e.g.
`python Practical_6_GAN_Realistic_Images.py --epochs 3`.
Practical 3: `--demo` runs a scripted chat. Practical 5: `--show` opens a window, `--video 0` uses the webcam.
Practical 8: `--generate_only` reuses the saved fine-tuned model. Practical 9: `--generate` reuses generator.pth.




# How to Run the AAI Practicals

## One-time setup (from the main folder)

```bash
pip install -r requirements.txt
```

## Run each practical

`cd` into the practical's folder, then run its command.

| No. | Folder | Command |
|---|---|---|
| 1a | Practical_01_CNN_and_RNN | `python Practical_1a_CNN_Image_Classification.py` |
| 1b | Practical_01_CNN_and_RNN | `python Practical_1b_RNN_LSTM_Sentiment.py` |
| 2 | Practical_02_NLP_Sentiment_Analysis | `python Practical_2_NLP_Sentiment_Analysis.py` |
| 3 | Practical_03_Transformer_Chatbot | `python Practical_3_Transformer_Chatbot.py` (type `exit` to quit) |
| 4 | Practical_04_Recommendation_System | `python Practical_4_Recommendation_System.py --user 5` |
| 5 | Practical_05_Object_Detection | `python Practical_5_Object_Detection.py --show` |
| 6 | Practical_06_GAN_TensorFlow | `python Practical_6_GAN_Realistic_Images.py` |
| 7 | Practical_07_Reinforcement_Learning | `python Practical_7_Reinforcement_Learning.py` |
| 8 | Practical_08_Text_Generation_GPT2 | `python Practical_8_Text_Generation_GPT2.py` |
| 9 | Practical_09_GAN_PyTorch | `python Practical_9_GAN_PyTorch_Image_Generation.py` |
| 10a | Practical_10_Hyperparameter_Optimization | `python Practical_10a_Evolutionary_Algorithm_Tuning.py` |
| 10b | Practical_10_Hyperparameter_Optimization | `python Practical_10b_Bayesian_Optimization_Tuning.py` |

## Tips

- Keep the internet on for the first run of 1a, 1b, 2, 3, 4, 5, 6, 8 and 9. They download their datasets or models, and later runs reuse them.
- To run faster, add `--epochs 3` to 1a, 1b, 4, 6, 8 or 9.
- To see a sample chat in Practical 3 without typing, use `--demo`.
- Plots and generated images are saved in an `outputs/` folder inside each practical (`generated_images/` for Practical 9).