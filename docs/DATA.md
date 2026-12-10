# Data sources and licences

No raw data are stored in this repository. `scripts/download_data.py` fetches both
datasets through the Kaggle API; on Kaggle itself, attach them with **Add Input**.

## Yelp

| | |
|---|---|
| Primary source | Yelp Open Dataset, <https://www.yelp.com/dataset> |
| Copy used in the experiments | Kaggle, `adamamer2001/yelp-complete-open-dataset-2024` ("Yelp Complete Open Dataset 04.2024"), <https://www.kaggle.com/datasets/adamamer2001/yelp-complete-open-dataset-2024> |
| Kaggle licence field | "Other (specified in description)", which links the Yelp Dataset User Agreement |
| Terms | Yelp Dataset User Agreement, last updated 7 July 2023. Section 4(A) prohibits distributing the Data and 4(D) prohibits sharing or making it available to third parties. Section 5 makes derivative works Yelp's property. Section 4(E) permits academic publications about the use of the Data. |
| Files read | `yelp_dataset/yelp_academic_dataset_{review,user,business}.json`, `yelp_photos/photos.json`, `yelp_photos/photos/*.jpg` |
| Caps applied by the notebook | first 1,000,000 reviews, 200,000 user records; after filtering: 20,000 most active users and 10,000 most reviewed items (see `CFG` in the notebook) |

Because of 4(A)/(D) and Section 5, the per-user evaluation files in `supporting_information/`
identify users only by their position in the evaluation order (`user_idx`). They contain no
Yelp `user_id` and no business ids.

## Google Maps Restaurant Reviews

| | |
|---|---|
| Source | Kaggle, `denizbilginn/google-maps-restaurant-reviews`, <https://www.kaggle.com/datasets/denizbilginn/google-maps-restaurant-reviews> |
| Size | 1,100 reviews of 100 restaurants, one photo per review |
| Kaggle licence field (checked 2026-12-07) | "Database: Open Database, Contents: © Original Authors" |
| Consequence | Open Database Licence for the database structure; the review texts and photos remain the property of their authors and are not redistributed. The reviewer names (`author_name`) are not written to any output file. |

**Correction:** `Dataset.txt` in the earlier repository `kaihan1359/Multi-source-Recommender-System-`
names `hwwang98/google-restaurants`. That is not the dataset the notebooks read. Every
notebook in this repository uses `denizbilginn/google-maps-restaurant-reviews`.

