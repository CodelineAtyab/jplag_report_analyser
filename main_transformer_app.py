import os
import json
import glob

def analyze_plagiarism_reports():
    """
    Reads all .json files from inc_reports directory, processes them,
    and generates a summary .json file.
    """
    reports_dir = 'inc_reports'
    output_file = 'plagiarism_summary.json'
    plagiarism_threshold = 0.39

    if not os.path.exists(reports_dir):
        print(f"Directory '{reports_dir}' not found. Creating it with a sample report.")
        os.makedirs(reports_dir)
        sample_report_path = os.path.join(reports_dir, 'from_suhaila-from_mouther.json')
        with open(sample_report_path, 'w') as f:
            json.dump({
                "id1": "from_suhaila",
                "id2": "from_mouther",
                "similarities": {
                    "AVG": 0.7077841333001741,
                    "MAX": 0.803954802259887
                },
                "matches": [{
                    "firstFile": "from_suhaila\\main.py",
                    "secondFile": "from_mouther\\main.py",
                    "tokens": 257
                }]
            }, f, indent=4)

    json_files = glob.glob(os.path.join(reports_dir, '*.json'))
    team_data = {}

    for file_path in json_files:
        filename = os.path.basename(file_path)
        parts = filename.replace('.json', '').split('-')
        if len(parts) == 2 and parts[0].startswith('from_') and parts[1].startswith('from_'):
            name1 = parts[0][5:]
            name2 = parts[1][5:]
        else:
            continue

        with open(file_path, 'r') as f:
            try:
                content = json.load(f)
            except json.JSONDecodeError:
                print(f"Warning: Could not decode JSON from {file_path}")
                continue

        max_similarity = content.get('similarities', {}).get('MAX', 0)
        matches = content.get('matches', [])

        # Initialize team members if not present
        for name in [name1, name2]:
            if name not in team_data:
                team_data[name] = {
                    'team_member_name': name,
                    'plagiarism_percentage': 0,
                    'copied_by': [],
                    'scripts_copies': set()
                }

        # Update data for name1
        team_data[name1]['plagiarism_percentage'] = max(team_data[name1]['plagiarism_percentage'], max_similarity)
        if name2 not in team_data[name1]['copied_by']:
            team_data[name1]['copied_by'].append(name2)
        for match in matches:
            script_name = os.path.basename(match.get('firstFile', ''))
            if script_name:
                team_data[name1]['scripts_copies'].add(script_name)

        # Update data for name2
        team_data[name2]['plagiarism_percentage'] = max(team_data[name2]['plagiarism_percentage'], max_similarity)
        if name1 not in team_data[name2]['copied_by']:
            team_data[name2]['copied_by'].append(name1)
        for match in matches:
            script_name = os.path.basename(match.get('secondFile', ''))
            if script_name:
                team_data[name2]['scripts_copies'].add(script_name)

    # Final processing and conversion to list
    result_list = []
    for name, data in team_data.items():
        percentage = data['plagiarism_percentage'] * 100
        data['plagiarism_detected'] = percentage > (plagiarism_threshold * 100)
        
        if data['plagiarism_detected']:
            data['plagiarism_percentage'] = round(percentage, 2)
            data['scripts_copies'] = sorted(list(data['scripts_copies']))
            result_list.append(data)
        
    # Sort by team member name
    result_list.sort(key=lambda x: x['team_member_name'])

    with open(output_file, 'w') as f:
        json.dump(result_list, f, indent=4)

    print(f"Analysis complete. Output written to {output_file}")

if __name__ == '__main__':
    analyze_plagiarism_reports()
