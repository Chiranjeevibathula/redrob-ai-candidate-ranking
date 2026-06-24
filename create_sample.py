import json

with open("/Users/dspl_018/Downloads/redrob_ranker/candidates.jsonl") as fin, open("sample_candidates.jsonl", "w") as fout:
    for i, line in enumerate(fin):
        if i >= 200:
            break
        fout.write(line)

print("Sample file created!")