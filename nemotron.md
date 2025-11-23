nemotron api
ID
6f7c3e57-047f-40c5-bef8-1f809f987bec
Name
NVIDIABuild-Autogen-81
Expiration
05/23/2026
API Key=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
step 2
$ docker login nvcr.io
Username: $oauthtoken
Password: <PASTE_API_KEY_HERE>

step 3
curl -X 'POST' \
'http://0.0.0.0:8000/v1/chat/completions' \
    -H 'Accept: application/json' \
    -H 'Content-Type: application/json' \
    -d '{
        "model": "nvidia/nemotron-nano-12b-v2-vl",
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "What is in this image?"
                    },
                    {
                        "type": "image_url",
                        "image_url":
                            {
                                "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dd/Gfp-wisconsin-madison-the-nature-boardwalk.jpg/2560px-Gfp-wisconsin-madison-the-nature-boardwalk.jpg"
                            }
                    }
                ]
            }
        ],
        "max_tokens": 1024
    }'
