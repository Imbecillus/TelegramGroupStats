# NOTE: This script needs the exported chat in JSON format. Pass the location of the file as the last argument.
print('TELEGRAM GROUP STATS')

# IMPORTS
import sys
import json
import argparse
import random
from datetime import datetime
from datetime import timedelta

custom_stop_words = ['schon', 'immer', 'halt', 'wäre', 'mehr', 'heute', 'morgen', 'gestern', 'ganz', 'hätte', 'hast', 'gerade', 'einfach', 'gibt']

christmas_colors = [[22, 91, 51], [20, 107, 58], [248, 178, 41], [234, 70, 48], [187, 37, 40]]

# FUNCTIONS
def sort_and_print(items, percentages=False, stop_at=None, replace_member_names=False):
    sorted_items = sorted(items, key=lambda key_value: key_value[1], reverse=True)

    n = 0

    if not percentages:
        for name, number in sorted_items:
            if replace_member_names:
                name = name_from_uid[name]

            print(f'{n+1} -- {name}: {number}')

            n += 1
            if stop_at is not None:
                if n == stop_at:
                    return
    else:
        total = percentages
        for name, number in sorted_items:
            if replace_member_names:
                name = name_from_uid[name]

            print(f'{n+1} -- {name}: {number} ({round(100 * number / total, 2)}%)')

            n += 1
            if stop_at is not None:
                if n == stop_at:
                    return


def save_csv(dictionary, csv_path, replace_member_names=False):
    print(f'  exporting to {csv_path}')
    with open(csv_path, 'w+', encoding='utf-8') as f:
        f.write('Entry;Count;Handle\n')
        for k in dictionary.keys():
            if (dictionary[k] <= 10):
                continue

            if not replace_member_names:
                f.write(f'{k};{dictionary[k]}\n')
            else:
                f.write(f'{name_from_uid[k]};{dictionary[k]}\n')
        f.close()


# Like str.strip(), but removes the entire rest of the string after a char has been found
def advanced_strip(word, characters):
    for i in range(len(characters)):
        c = characters[i]
        ix = word.find(c)
        if ix != -1:
            word = word[:ix]

    return word


def strip_formatting(input):
    if type(input) is list:
        text = ""

        for text_part in input:
            if type(text_part) is dict:
                text += text_part['text']
            else:
                text += text_part

        return text
    else:
        return input



def random_colors(word, font_size, position, orientation, random_state=None, **kwargs):
    r = random.randint(0, 4)
    return f'rgb({selected_colors[r][0]}, {selected_colors[r][1]}, {selected_colors[r][2]})'


# Parsing arguments
json_paths = []
export_csv = False
export_json = False
show_visualization = False
export_visualization = False

parser = argparse.ArgumentParser(description='Analyses json exported Telegram chats for user activity, frequency of hashtags and #memberzahl.')
parser.add_argument('json_paths', metavar='P', type=str, nargs=argparse.REMAINDER, help='path(s) to the json exports')
parser.add_argument('--json', action='store_true', help='Save json exports')
parser.add_argument('--csv', action='store_true', help='Save csv exports')
parser.add_argument('--vis', dest='vis', action='store_true', help='Create visualizations')
parser.add_argument('--png', action='store_true', help='Save png exports of visualizations')
parser.add_argument('--member_history', nargs='?', help='Import a json file of past #memberzahl values')
parser.add_argument('--log', action='store_true', help='Logarithmic scales for visualizations')
parser.add_argument('--p', dest='print', nargs='?', type=int, help='Print p stats to command line. Set to -1 to print everything.')
parser.add_argument('--from', dest='starting_time', nargs='?', help='Starting timestamp. Format: "YYYY/MM/DD-HH:MM:SS"')
parser.add_argument('--to', dest='stopping_time', nargs='?', help='Stopping timestamp. Format: "YYYY/MM/DD-HH:MM:SS"')
parser.add_argument('--hashtag', dest='hashtag_export', action='append', help='Specify a hashtag. The script will find each occurence of the hashtag and the message it was used in reply to and export it as a csv list. Can be used multiple times for multiple hashtags.')
parser.add_argument('--wc', dest='word_cloud', action='store_true', help='Generate word cloud.')
parser.add_argument('--wcu', dest='word_cloud_users', type=str, metavar='uid', action='append', help='Generate word cloud for user [uid]. Can be used multiple times for multiple word clouds.')
parser.add_argument('--e', dest='emojis', action='store_true', help='Count emoji stats')
parser.add_argument('--d', dest='directions', action='store_true', help='Count stats for directions')
parser.add_argument('--image', dest='image', nargs='?', help='An image to be used for wordcloud generation')
parser.add_argument('--in', dest='config', type=str, help='A config file which contains one json path per line')
parser.add_argument('--user_dict', dest='userdict', type=str, help='A json file which contains a dictionary of user ids and names')
parser.add_argument('--vis_member_cutoff', type=int, nargs='?', dest='vis_member_cutoff', help='How many messages a user has to have sent to be included in the visualization.')
parser.add_argument('--vis_hashtags_cutoff', type=int, nargs='?', dest='vis_hashtag_cutoff', help='How many messages a user has to have sent to be included in the visualization.')
parser.add_argument('--color_scheme', type=str, help='The color scheme for wordclouds and graphs. Currently supported: christmas.')

arguments = parser.parse_args(sys.argv[1:])

show_visualization = arguments.vis
if show_visualization:
    if (arguments.vis_member_cutoff):
        vis_member_cutoff = arguments.vis_member_cutoff
    else:
        vis_member_cutoff = 100
    if (arguments.vis_hashtag_cutoff):
        vis_hashtag_cutoff = arguments.vis_hashtag_cutoff
    else:
        vis_hashtag_cutoff = 10
export_visualization = arguments.png
export_csv = arguments.csv
export_json = arguments.json
if arguments.hashtag_export is not None:
    export_hashtags = [x.lower() for x in arguments.hashtag_export]
else:
    export_hashtags = []
    json_paths = []
if arguments.config:
    with open(arguments.config, 'r', encoding='utf-8') as f:
        line = f.readline()
        while line:
            json_paths.append(line.replace('\n', ''))
            line = f.readline()
if arguments.json_paths:
    for x in arguments.json_paths:
        json_paths.append(x)
print(json_paths)
p = arguments.print
generate_wordcloud = arguments.word_cloud
if generate_wordcloud:
    from stop_words import safe_get_stop_words
    stop_words = safe_get_stop_words('de')
    for word in custom_stop_words:
        stop_words.append(word)
    print('Stop words:')
    print(stop_words)
    if arguments.image:
        import numpy as np
        from PIL import Image
        wordcloud_mask = np.array(Image.open(arguments.image))
        use_mask = True
    else:
        wordcloud_mask = None
        use_mask = False

if arguments.color_scheme == 'christmas':
    selected_colors = christmas_colors
    selected_colors_plt = [[c[0]/255, c[1]/255, c[2]/255] for c in selected_colors]
    color_function = random_colors
else:
    selected_colors = None
    selected_colors_plt = ['blue']
    color_function = None

wordcloud_users = arguments.word_cloud_users
if arguments.starting_time is not None:
    starting_time = datetime.strptime(arguments.starting_time, '%Y/%m/%d-%H:%M:%S')
else:
    starting_time = None
if arguments.stopping_time is not None:
    stopping_time = datetime.strptime(arguments.stopping_time, '%Y/%m/%d-%H:%M:%S')
else:
    stopping_time = None
emojis = arguments.emojis
directions = arguments.directions


# Importing chat exports
messagelist = {}
for json_path in json_paths:
    print(f'Importing chat export from {json_path}', end=' ')
    json_dict = json.load(open(json_path, 'r', encoding='utf-8'))
    chat_name = json_dict['name']
    json_dict = json_dict['messages']
    for m in json_dict:
        messagelist[m['id']] = m
    print('done.')

n_messages = len(messagelist)
n = 0

print(f'Parsing through {n_messages} messages.')
members = {}
members_characters_total = {}
members_characters_average = {}
hashtags = {}
memberzahl_log = {}

# Importing memberzahl history (if given)
if arguments.member_history is not None:
    memberzahl_log = json.load(open(arguments.member_history, 'r', encoding='utf-8'))

# Initialize member dictionary and import (if given)
name_from_uid = {}
if arguments.userdict is not None:
    name_from_uid = json.load(open(arguments.userdict, 'r', encoding='utf-8'))

# Initialize dictionary of hashtag histories
hashtag_history = {}
for hashtag in export_hashtags:
    hashtag_history[hashtag] = []

# Initialize dictionaries for wordclouds
all_words = {}
user_wordclouds = {}

# Initialize dictionary for emojis
if emojis:
    dict_emojis = {}
    emoji_names = {}
    import demoji
    demoji.download_codes()

# Initialize dictionary for directions
if directions:
    dict_directions = {}

# Initialize dictionary for number of links
dict_user_links = {}

# Initialize dictionary for number of links per message
dict_user_links_per_message = {}

newest_message = -1
activity_by_weekday_hour = [[0 for _ in range(24)] for _ in range(7)]

for m_id in messagelist.keys():
    m = messagelist[m_id]
    log_memberzahl = False

    n = n + 1
    if n % int(0.05 * n_messages) == 0:
        print(f' {round(n / n_messages * 100, 2)}%')

    m_time = None
    if starting_time is not None or stopping_time is not None:
        m_time = datetime.strptime(m.get('date'), '%Y-%m-%dT%H:%M:%S')

    # Skip message if it is from before the set starting time
    if starting_time is not None:
        difference = m_time - starting_time
        if (difference / timedelta(seconds=1)) < 0:
            continue
        else:
            print(f'  Reached starting time ({starting_time})')
            starting_time = None

    # Skip message if it is from after the set stopping time
    if stopping_time is not None:
        difference = stopping_time - m_time
        if (difference / timedelta(seconds=1)) <= 0:
            print(f'  Reached stopping time ({stopping_time})')
            break

    if show_visualization:
        if m_time is None and m.get('date') is not None:
            m_time = datetime.strptime(m.get('date'), '%Y-%m-%dT%H:%M:%S')
        if m_time is not None:
            activity_by_weekday_hour[m_time.weekday()][m_time.hour] += 1

    # Get sender id, but ignore "user" prefix for compatibility with old exports
    sender = str(m.get('from_id', None)).replace('user', '')
    if sender:
        if sender not in members.keys():
            members[sender] = 1
        else:
            members[sender] += 1

        if sender not in name_from_uid.keys():
            name_from_uid[sender] = m.get('from', None)

    text = m.get('text', None)
    if text:
        # Strip formatting
        text = strip_formatting(text)

        # Replace newlines with whitespace
        text = text.replace('\\n',' ').lower()
        text = text.replace('\n',' ').lower()

        # Save length of message
        if sender not in members_characters_total.keys():
            members_characters_total[sender] = len(text)
        else:
            members_characters_total[sender] += len(text)

        # Get emojis in message text
        if emojis:
            msg_emojis = demoji.findall(text)
            for e in msg_emojis.keys():
                if e in dict_emojis:
                    dict_emojis[e] += 1
                else:
                    dict_emojis[e] = 1
                    emoji_names[e] = msg_emojis[e]

        # Look for hashtags in message text
        text = text.split()

        for word in text:
            if word.startswith('#'):
                # Find and remove characters that can't be part of hashtags
                word = advanced_strip(word, '()[]/\\?!%&.,;:-')

                # If there's more than the '#' left, add to the dictionary
                if len(word) > 1:
                    if word not in hashtags.keys():
                        hashtags[word] = 1
                    else:
                        hashtags[word] += 1

                if word == '#memberzahl':
                    log_memberzahl = True

                if word[1:] in export_hashtags:
                    hashtag_message = strip_formatting(m.get('text', None)).replace('\n', ' ')
                    
                    replied_to_message = m.get('reply_to_message_id', None)
                    if replied_to_message is not None:
                        replied_to_message = messagelist.get(replied_to_message, None)
                        if replied_to_message is not None:
                            replied_to_message = strip_formatting(replied_to_message.get('text', None)).replace('\n', ' ')

                    tagging_user = m.get('from', None)

                    new_entry = [tagging_user, replied_to_message, hashtag_message]
                    hashtag_history[word[1:]].append(new_entry)
            elif directions and word.startswith('*') and word.endswith('*'):
                if word in ['*', '**', '*-*', '*.*']:
                    continue
                if word not in dict_directions:
                    dict_directions[word] = 1
                else:
                    dict_directions[word] += 1
            elif word.startswith('http'):
                if sender not in dict_user_links:
                    dict_user_links[sender] = {
                        'internal': 0,
                        'external': 0
                    }

                if word.find('t.me/') >= 0:
                    dict_user_links[sender]['internal'] += 1
                else:
                    dict_user_links[sender]['external'] += 1
            else:
                word = advanced_strip(word, '()[]/\\?!%&.,;:-')
                if generate_wordcloud:
                    if len(word) > 3 and word not in stop_words:
                        if word not in all_words:
                            all_words[word] = 1
                        else:
                            all_words[word] += 1

                    if wordcloud_users and sender in wordcloud_users:
                        if sender not in user_wordclouds:
                            user_wordclouds[sender] = {}

                        if len(word) > 3 and word not in stop_words and not word.startswith('@'):
                            if word not in user_wordclouds[sender]:
                                user_wordclouds[sender][word] = 1
                            else:
                                user_wordclouds[sender][word] += 1

        
        if log_memberzahl and len(text) == 2:
            # Contains #memberzahl and only two words. One is the hashtag, the other is the number
            try:
                if text[0] == "#memberzahl":
                    memberzahl = int(text[1].replace('.', ''))
                else:
                    memberzahl = int(text[0].replace('.', ''))

                timestamp = m.get('date')
                
                memberzahl_log[timestamp] = memberzahl
            except:
                print('  Unexpected occurence of #memberzahl; skipped')

# Calculate average message lengths
for sender in members_characters_total.keys():
    members_characters_average[sender] = members_characters_total[sender] / members[sender]
    if sender in dict_user_links:
        dict_user_links_per_message[sender] = (dict_user_links[sender]['internal'] + dict_user_links[sender]['external']) / members[sender]


print(f'Found {len(members)} people who wrote a message and {len(hashtags)} unique hashtags.')
print(f'Found {len(memberzahl_log)} times #memberzahl.')
print('')

# Sorting and printing...
print('HASHTAGS')
if p >= 0:
    sort_and_print(hashtags.items(), stop_at=p)
print(' ')

print('USERS')
if p >= 0:
    sort_and_print(members.items(), percentages=n_messages, stop_at=p, replace_member_names=True)

if emojis:
    print('EMOJIS')
    if p >= 0:
        emoji_name_dict = {}
        for e in dict_emojis:
            emoji_name_dict[emoji_names[e]] = dict_emojis[e]
        sort_and_print(emoji_name_dict.items(), percentages=n_messages, stop_at=p)

if directions:
    print('DIRECTIONS')
    if p >= 0:
        sort_and_print(dict_directions.items(), stop_at=p)

if not json_path:
    json_path = './export.json'
members_file = json_path.split('\\')[-1][0:-5] + '_members'
hashtags_file = json_path.split('\\')[-1][0:-5] + '_hashtags'
memberzahl_file = json_path.split('\\')[-1][0:-5] + '_memberzahl'
words_file = json_path.split('\\')[-1][0:-5] + '_words'
emojis_file = json_path.split('\\')[-1][0:-5] + '_emojis'
directions_file = json_path.split('\\')[-1][0:-5] + '_directions'

# Export json files
if export_json:
    print('Exporting json files...')
    json.dump(members, open(members_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(hashtags, open(hashtags_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(memberzahl_log, open(memberzahl_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(name_from_uid, open(members_file + '_key.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(all_words, open(words_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    if emojis:
        json.dump(dict_emojis, open(emojis_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)
    if directions:
        json.dump(dict_directions, open(directions_file + '.json', 'w', encoding='utf-8'), ensure_ascii=False)

# Export csv files
if export_csv:
    print('Exporting csv files...')
    save_csv(members, members_file + '.csv', True)
    save_csv(hashtags, hashtags_file + '.csv')
    save_csv(memberzahl_log, memberzahl_file + '.csv')
    save_csv(all_words, words_file + '.csv')
    if emojis:
        save_csv(dict_emojis, emojis_file + '.csv')
    if directions:
        save_csv(dict_directions, directions_file + '.csv')

for hashtag in export_hashtags:
    print(f'Exporting csv file for {hashtag}...')
    path = json_path.split('\\')[-1][0:-5] + '_' + hashtag + '.csv'
    with open(path, 'w+', encoding='utf-8') as f:
        f.write('Tagger;Feedline;Punchline\n')

        for entry in hashtag_history[hashtag]:
            f.write(f'"{entry[0]}";"{entry[1]}";"{entry[2]}"\n')
        f.close()

if show_visualization:
    print('Showing visualizations...')
    import matplotlib.pyplot as plt

    chart_primary = selected_colors_plt[0] if selected_colors_plt else '#4C78A8'
    chart_secondary = selected_colors_plt[2] if len(selected_colors_plt) > 2 else '#F58518'

    def finish_figure(fig, filename):
        fig.tight_layout()
        if export_visualization:
            fig.savefig(filename, dpi=180, bbox_inches='tight')
        plt.show()
        plt.close(fig)

    def style_axis(ax):
        ax.set_axisbelow(True)
        ax.grid(axis='x', color='#D9E1E8', linestyle='--', linewidth=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y', length=0)

    def plot_ranked_bars(data, title, xlabel, filename, cutoff=None):
        items = sorted(data.items(), key=lambda item: item[1], reverse=True)
        if cutoff is not None:
            items = [item for item in items if item[1] >= cutoff]
        if arguments.log:
            items = [item for item in items if item[1] > 0]
        items = items[:20]
        if not items:
            print(f'    No data to plot for {title}')
            return

        labels = [str(name_from_uid.get(key, key)) for key, _ in items]
        values = [value for _, value in items]
        figure_height = max(4, 1.8 + 0.34 * len(items))
        fig, ax = plt.subplots(figsize=(11, figure_height))
        positions = list(range(len(items)))
        ax.barh(positions, values[::-1], color=chart_primary, height=0.72)
        ax.set_yticks(positions)
        ax.set_yticklabels(labels[::-1])
        ax.set_xlabel(xlabel)
        ax.set_title(title, loc='left', fontweight='bold', pad=12)
        style_axis(ax)
        ax.margins(x=0.18)
        if arguments.log:
            ax.set_xscale('log')
        for position, value in zip(positions, values[::-1]):
            value_label = f'{value:,.1f}' if isinstance(value, float) else f'{value:,}'
            ax.annotate(value_label, (value, position), xytext=(5, 0),
                        textcoords='offset points', va='center', fontsize=8)
        finish_figure(fig, filename)

    print('   Users')
    visible_members = {
        user_id: count for user_id, count in members.items()
        if count >= vis_member_cutoff
    }
    plot_ranked_bars(visible_members, f'Most active members in {chat_name}',
                     'Messages', members_file + '.png')

    visible_characters = {
        user_id: count for user_id, count in members_characters_total.items()
        if user_id in visible_members
    }
    print('    Total character count')
    plot_ranked_bars(visible_characters, f'Characters sent in {chat_name}',
                     'Characters', members_file + '_characters.png')

    visible_averages = {
        user_id: count for user_id, count in members_characters_average.items()
        if user_id in visible_members
    }
    print('    Average character count')
    plot_ranked_bars(visible_averages, f'Average message length in {chat_name}',
                     'Characters per message', members_file + '_average_length.png')

    print('    Number of links')
    link_totals = {
        user_id: values['internal'] + values['external']
        for user_id, values in dict_user_links.items()
        if user_id in visible_members
    }
    link_items = sorted(link_totals.items(), key=lambda item: item[1], reverse=True)[:20]
    if link_items:
        link_ids = [user_id for user_id, _ in link_items]
        labels = [str(name_from_uid.get(user_id, user_id)) for user_id in link_ids]
        internal = [dict_user_links[user_id]['internal'] for user_id in link_ids]
        external = [dict_user_links[user_id]['external'] for user_id in link_ids]
        positions = list(range(len(link_items)))
        fig, ax = plt.subplots(figsize=(11, max(4, 1.8 + 0.34 * len(link_items))))
        ax.barh(positions, internal[::-1], color=chart_primary, label='Internal')
        ax.barh(positions, external[::-1], left=internal[::-1],
                color=chart_secondary, label='External')
        ax.set_yticks(positions)
        ax.set_yticklabels(labels[::-1])
        ax.set_xlabel('Links')
        ax.set_title(f'Internal and external links in {chat_name}',
                     loc='left', fontweight='bold', pad=12)
        ax.legend(frameon=False)
        style_axis(ax)
        ax.margins(x=0.12)
        finish_figure(fig, members_file + '_links.png')
    else:
        print('    No data to plot for links')

    print('    Number of links per message')
    visible_links_per_message = {
        user_id: count for user_id, count in dict_user_links_per_message.items()
        if user_id in visible_members
    }
    plot_ranked_bars(visible_links_per_message,
                     f'Average links per message in {chat_name}',
                     'Links per message', members_file + '_links_per_message.png')

    print('   Hashtags')
    plot_ranked_bars(hashtags, f'Most used hashtags in {chat_name}',
                     'Uses', hashtags_file + '.png', cutoff=vis_hashtag_cutoff)

    if emojis:
        print('   Emojis')
        plot_ranked_bars(dict_emojis, f'Most used emojis in {chat_name}',
                         'Uses', emojis_file + '.png')

    if directions:
        print('   Directions')
        plot_ranked_bars(dict_directions, f'Most used directions in {chat_name}',
                         'Uses', directions_file + '.png')

    print('   Memberzahl')
    if memberzahl_log:
        memberzahl_data = sorted(
            ((datetime.strptime(timestamp, '%Y-%m-%dT%H:%M:%S'), count)
             for timestamp, count in memberzahl_log.items()),
            key=lambda item: item[0]
        )
        dates = [item[0] for item in memberzahl_data]
        counts = [item[1] for item in memberzahl_data]
        fig, ax = plt.subplots(figsize=(11, 5))
        ax.plot(dates, counts, marker='o', markersize=4, linewidth=2,
                color=chart_primary)
        ax.set_title(f'Member count over time in {chat_name}',
                     loc='left', fontweight='bold', pad=12)
        ax.set_ylabel('Members')
        ax.set_ylim(bottom=0)
        ax.grid(axis='both', color='#D9E1E8', linestyle='--', linewidth=0.7)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        fig.autofmt_xdate()
        finish_figure(fig, memberzahl_file + '.png')
    else:
        print('    No memberzahl history to plot')

    print('   Activity by weekday and hour')
    weekday_labels = ['Monday', 'Tuesday', 'Wednesday', 'Thursday',
                      'Friday', 'Saturday', 'Sunday']
    max_activity = max(max(row) for row in activity_by_weekday_hour)
    color_max = max(max_activity, 1)
    fig, ax = plt.subplots(figsize=(13, 5.5))
    image = ax.imshow(activity_by_weekday_hour, aspect='auto', cmap='Blues',
                      interpolation='nearest', vmin=0, vmax=color_max)
    ax.set_xticks(list(range(24)))
    ax.set_xticklabels([f'{hour:02d}:00' for hour in range(24)])
    ax.set_yticks(list(range(7)))
    ax.set_yticklabels(weekday_labels)
    ax.set_title(f'Messages by weekday and hour in {chat_name}',
                 loc='left', fontweight='bold', pad=12)
    ax.set_xlabel('Hour of day')
    ax.set_ylabel('Day of week')
    ax.set_xticks([hour - 0.5 for hour in range(25)], minor=True)
    ax.set_yticks([day - 0.5 for day in range(8)], minor=True)
    ax.grid(which='minor', color='white', linestyle='-', linewidth=1.5)
    ax.tick_params(which='minor', bottom=False, left=False)
    ax.tick_params(axis='x', labelrotation=45)
    for day, hourly_counts in enumerate(activity_by_weekday_hour):
        for hour, count in enumerate(hourly_counts):
            text_color = 'white' if count > color_max * 0.55 else '#243447'
            ax.text(hour, day, str(count), ha='center', va='center',
                    color=text_color, fontsize=7)
    colorbar = fig.colorbar(image, ax=ax, pad=0.02)
    colorbar.set_label('Messages')
    finish_figure(fig, members_file + '_activity_by_weekday_hour.png')

if generate_wordcloud:
    print('Generating word clouds...')
    from wordcloud import WordCloud, ImageColorGenerator
    import matplotlib.colors as clr
    import matplotlib.pyplot as plt

    print(' Overall word cloud')

    cloud_all = WordCloud(width=1920, height=1080, background_color='white', mask=wordcloud_mask)
    cloud_all.generate_from_frequencies(all_words)

    if use_mask:
        if not color_function:
            color_function = ImageColorGenerator(wordcloud_mask)
        plt.imshow(cloud_all.recolor(color_func=color_function), interpolation='bilinear')
    else:
        plt.imshow(cloud_all, interpolation='bilinear')
    plt.axis('off')
    plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
    plt.show()

    print(' User word clouds...')
    for user in user_wordclouds:
        name = name_from_uid[user]
        print(f'   {name}')
        cloud_dict = user_wordclouds[user]
        cloud_user = WordCloud(width=1920, height=1080, background_color='white', mask=wordcloud_mask, contour_color='black', contour_width=1)
        cloud_user.generate_from_frequencies(cloud_dict)
        if use_mask:
            if not color_function:
                color_function = ImageColorGenerator(wordcloud_mask)
            plt.imshow(cloud_user.recolor(color_func=color_function), interpolation='bilinear')
            plt.axis('off')
            plt.title(name)
            plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
            plt.show()
        else:
            plt.imshow(cloud_user, interpolation='bilinear')
            plt.axis('off')
            plt.title(name)
            plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
            plt.show()

    if directions:
        print(' Directions word cloud...')
        cloud_directions = WordCloud(width=1920, height=1080, background_color='white', mask=wordcloud_mask)
        cloud_directions.generate_from_frequencies(dict_directions)
        if use_mask:
            if not color_function:
                color_function = ImageColorGenerator(wordcloud_mask)
            plt.imshow(cloud_directions.recolor(color_func=color_function), interpolation='bilinear')
            plt.axis('off')
            plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
            plt.show()
        else:
            plt.imshow(cloud_directions, interpolation='bilinear')
            plt.axis('off')
            plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
            plt.show()