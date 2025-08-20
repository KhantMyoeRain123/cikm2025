# Source Code For Open-Source LLM-based Relevance Assessment vs. Highly Reliable Manual Relevance Assessment: A Case Study

## Instructions To Carry Out The Relevance Assessments

1. Modify the `run_extract.sh` file with the appropriate values of the command line arguments.
2. Run the `run_extract.sh` file. This should produce two manual assessment files in the paths specified for `out_hard` and `out_easy` arguments.
3. Modify the `run_ra.sh` file with appropriate values.
4. **Start the Ollama server** (required for running the LLM).  
   - Make sure Ollama is installed on your system.  
   - Run `ollama serve` in a separate terminal before step 5.
5. Run the `run_ra.sh` file. This should produce the LLM assessments for the file specified in `input` in the path specified in `output`.

---

## Explanation of Arguments

### `run_extract.sh` (Qrels Filtering Step)

- `--ndcg_file` → Path to the Excel file containing the nDCG score matrix.  
- `--sheet` → Sheet name inside the Excel file (contains topic scores).  
- `--qrels` → Path to the full QRELS file with all relevance judgments.  
- `--out_hard` → Output file path for the filtered **hard topics** QRELS.  
- `--out_easy` → Output file path for the filtered **easy topics** QRELS.  
- `--count` → Number of topics to extract per type (hard/easy).  

This step filters the QRELS file into two smaller sets: **hard** and **easy** topics.

---

### `run_ra.sh` (Relevance Assessment Step)

- `--root` → Path to the ClueWeb12 root directory (location of HTML pages).  
- `--input` → QRELS file to be assessed (e.g., the filtered hard/easy QRELS from step 1).  
- `--output` → Output file where the new QRELS with LLM-assigned labels will be saved.  
- `--query_xml` → Path to the XML file containing queries and descriptions of information needs.  
- `--model` → Ollama model name to use (e.g., `qwen2.5:72b-instruct-q5_K_M`).  

This step runs the LLM to assign **relevance scores** (`L0`, `L1`, `L2`) to documents.
