# TelegramGroupStats
Obtain usage stats from any telegram group or chat.

## How to:
1. Export the telegram chat to a json file using the telegram desktop client. Copy / save the files into the TelegramGroupStats directory.

2. Run "get-stats.py" and pass the path to the json file. (Paths to multiple files may be given and will be combined.)

3. The script parses the JSON exports and reports the most active users and most-used hashtags. With `--vis`, it also displays charts including message activity by weekday and hour, plus member-count history when available (provided it has regularly been recorded using the hashtag `#memberzahl`).

The ranked charts show up to 20 entries, ordered from highest to lowest. User charts respect `--vis_member_cutoff`, and the hashtag chart respects `--vis_hashtags_cutoff`.

## Required arguments:
* --p: How many entries to print for each list.


## Optional arguments:
* --csv: Export stats as csv files
* --e: Count emoji stats.
* --from: Specify a starting timestamp (format: YYYY/MM/DD-HH:MM:SS)
* --hashtag: Specify a hashtag. The script will find each occurence of the hashtag and the message it was used in reply to and export it as a csv list. Multiple hashtags can be specified.
* --json: Export stats as json files
* --log: Use logarithmic scales for visualizations
* --member_history [PATH]: Import a json file of past #memberzahl values.
* --png: Save the visualizations as PNG files (use with --vis)
* --to: Specify a stopping timestamp (format: YYYY/MM/DD-HH:MM:SS)
* --vis: Create and display visualizations, including the weekday/hour activity heatmap.
* --wc: Generate a word cloud.
* --wcu [uid]: Additionally specify a user id. The script will also generate a word cloud for just this user.
* --image [PATH]: Specify the path to an image to be used as a mask for the shapes of the word clouds.