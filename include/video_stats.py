import requests
from datetime import date
import json
from dotenv import load_dotenv
import os
import pandas as pd

load_dotenv(dotenv_path="./.env")
API_KEY = os.getenv("API_KEY")
CHANNEL_HANDLE = os.getenv("CHANNEL_HANDLE")
MAX_RESULTS = 50
# API_KEY = Variable.get("API_KEY")
# CHANNEL_HANDLE = Variable.get("CHANNEL_HANDLE")
# MAX_RESULTS = 50


# @task
def get_playlist_id():
    try:
        url = f"https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&forHandle={CHANNEL_HANDLE}&key={API_KEY}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        # print(json.dumps(data, indent=2))
        channel_items = data["items"][0]
        channel_playlist_id = channel_items["contentDetails"]["relatedPlaylists"]["uploads"]
        # print(channel_playlist_id)
        return channel_playlist_id
    except requests.exceptions.RequestException as e:
        raise e


# @task
def get_video_ids(playlist_id):
    video_ids = []
    page_token = None
    base_url = f"https://youtube.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults={MAX_RESULTS}&playlistId={playlist_id}&key={API_KEY}"

    try:
        while True:
            url = base_url

            # print(page_token)
            if page_token:
                url += f"&pageToken={page_token}"

            response = requests.get(url)
            response.raise_for_status()
            data = response.json()
            # input(json.dumps(data, indent=4))

            for item in data.get("items", []):
                video_id = item["contentDetails"]["videoId"]
                video_ids.append(video_id)

            page_token = data.get("nextPageToken")

            if not page_token:
                break

        # print(video_ids)
        return video_ids
    except requests.exceptions.RequestException as e:
        raise e


# @task
def get_video_data(video_ids):
    extracted_data = []

    def batch_list(video_id_list, batch_size):
        for video_id in range(0, len(video_id_list), batch_size):
            yield video_id_list[video_id: video_id + batch_size]

    try:
        for batch in batch_list(video_ids, MAX_RESULTS):
            video_ids_str = ",".join(batch)
            url = f"https://youtube.googleapis.com/youtube/v3/videos?part=contentDetails&part=snippet&part=statistics&id={video_ids_str}&key={API_KEY}"
            response = requests.get(url)
            data = response.json()

            for item in data.get("items", []):
                video_id = item["id"]
                snippet = item["snippet"]
                content_details = item["contentDetails"]
                statistics = item["statistics"]

                video_data = {
                    "videoId": video_id,
                    "publishedAt": snippet["publishedAt"],
                    "title": snippet["title"],
                    "duration": content_details["duration"],
                    "viewCount": statistics.get("viewCount", None),
                    "likeCount": statistics.get("likeCount", None),
                    "commentCount": statistics.get("commentCount", None)
                }

                extracted_data.append(video_data)

        return extracted_data

    except requests.exceptions.RequestException as e:
        raise e


# @task
def save_to_json(extracted_data):
    file_path = f"./data/youtube_data_{date.today()}.json"
    with open(file_path, "w", encoding="utf-8") as json_outfile:
        json.dump(extracted_data, json_outfile, indent=4, ensure_ascii=False)
    print("Json file successfuly written")


# @task
def save_to_csv(extracted_data):
    # This function is to save the data as a csv file to be used as a dbt seed.
    file_path = f"./dbt/youtube_stats/seeds/youtube_data_{date.today()}.csv"
    stats_df = pd.DataFrame(extracted_data)
    stats_df.to_csv(file_path, index=False)


# if __name__ == "__main__":
#     playlist_id = get_playlist_id()
#     video_ids = get_video_ids(playlist_id)
#     video_data = get_video_data(video_ids)
#     save_to_json(video_data)
#     save_to_csv(video_data)
