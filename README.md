# YU DOWNLOADER

A small Flask + FFmpeg media converter for files the user owns or is authorized to process.

## Deploy on Render
1. Upload this project folder to a GitHub repository.
2. In Render choose **New + → Blueprint** and select that repository (or create a Docker Web Service).
3. Render detects `render.yaml` and the Dockerfile. Deploy.
4. Open the generated `onrender.com` URL.

## Local run
Install Docker, then:
`docker build -t yu-downloader .`
`docker run -p 10000:10000 yu-downloader`

## Important
This app converts a media file uploaded by the user. It does not download videos from YouTube URLs. Only upload media you own or have permission to download/process. Max upload size is 500 MB. Free hosting may sleep or have resource/time limits.
