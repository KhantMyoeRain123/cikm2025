import pandas as pd
import argparse
from pathlib import Path


def extract_topics(excel_file, sheet_name, count_each):
    df = pd.read_excel(excel_file, sheet_name=sheet_name)

    hard_topics = []
    easy_topics = []

    count = 0
    for i, topic_id in enumerate(df["TopicID"]):
        if i == len(df["TopicID"]) - 1:  # skip last row with "Mean"
            break
        if count < count_each:
            hard_topics.append(str(topic_id))
        else:
            easy_topics.append(str(topic_id))
        count += 1

    assert len(hard_topics) == count_each, "Not enough hard topics extracted"
    assert len(easy_topics) == count_each, "Not enough easy topics extracted"
    return hard_topics, easy_topics


def filter_qrels(qrels_file, hard_topics, easy_topics):
    hard, easy = [], []
    with open(qrels_file, "r") as f:
        for line in f:
            topic_id = line.split()[0]
            if topic_id in hard_topics:
                hard.append(line)
            elif topic_id in easy_topics:
                easy.append(line)
    return hard, easy


def write_output(lines, out_file):
    with open(out_file, "w") as f:
        f.writelines(lines)


def main(args):
    print("Extracting topics from Excel...")
    hard_topics, easy_topics = extract_topics(args.ndcg_file, args.sheet, args.count)

    print("Filtering QRELS...")
    hard_run, easy_run = filter_qrels(args.qrels, hard_topics, easy_topics)

    print(f"Writing {len(hard_run)} lines to {args.out_hard}")
    write_output(hard_run, args.out_hard)

    print(f"Writing {len(easy_run)} lines to {args.out_easy}")
    write_output(easy_run, args.out_easy)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Filter QRELS into easy and hard sets.")
    parser.add_argument("--ndcg_file", default="../data/3pointrel_nDCG.xlsx", help="Path to Excel file")
    parser.add_argument("--sheet", default="www3.www3Eruns.3pointrel.nev.MS", help="Sheet name")
    parser.add_argument("--qrels", default="../data/ntcir15www2+3corrected.qrels", help="QRELS file")
    parser.add_argument("--out_hard", default="../data/qrels_filtered_hard", help="Output file for hard topics")
    parser.add_argument("--out_easy", default="../data/qrels_filtered_easy", help="Output file for easy topics")
    parser.add_argument("--count", type=int, default=40, help="Number of topics per type")

    args = parser.parse_args()
    main(args)
