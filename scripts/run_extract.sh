#!/bin/bash
python3 extract_by_topic.py \
  --ndcg_file ../data/3pointrel_nDCG.xlsx \
  --sheet www3.www3Eruns.3pointrel.nev.MS \
  --qrels ../data/ntcir15www2+3corrected.qrels \
  --out_hard ../data/qrels_filtered_hard2 \
  --out_easy ../data/qrels_filtered_easy2 \
  --count 40
