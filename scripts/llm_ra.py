import argparse
from pathlib import Path
from bs4 import BeautifulSoup
import xmltodict
from ollama import chat


def extract_text_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text(separator="\n", strip=True)


def read_document_by_id(doc_id: str, root: str) -> str:
    doc_id_split = doc_id.split("-")
    id_val = doc_id_split[1][:2]  # first 2 chars

    file_path = Path(root) / id_val / f"{doc_id}.html"
    if not file_path.exists():
        return ""

    with open(file_path, "r", errors="ignore") as file:
        html_content = file.read()

    return extract_text_from_html(html_content)


def read_query_xml(file_name: str):
    with open(file_name, "r") as file:
        xml_string = file.read()
        queries = xmltodict.parse(xml_string)
    return {q['qid']: [q['content'], q['description']] for q in queries['queries']['query']}


def assess_relevance(model: str, passage: str, query: str, description: str) -> str:
    prompt = f"""
You are a relevance assessor for passages retrieved by a search engine. You will be provided with a query, a description of the information need, and a document passage.

Your task is to output ONLY a single integer: 0, 1, or 2, based on the following relevance criteria:

0 = Not Relevant: The passage does not meet the user's information need.
1 = Relevant: it is *possible* that the user with the information need shown will find this page relevant.
2 = Highly Relevant: it is *likely* that the user with the information need shown will find this page relevant.

Passage: {passage}
Query: {query}
Information need: {description}
Only return a single number (0 (Not Relevant), 1 (Relevant), or 2 (Highly Relevant)). Do not add explanations or any other text. Always make sure to give a relevance score.
"""
    response = chat(
        model=model,
        messages=[{"role": "user", "content": prompt.strip()}]
    )
    return response["message"]["content"]


def process_qrels(input_file: str, output_file: str, query_xml: str, root: str, model: str):
    topic_id_to_query = read_query_xml(query_xml)

    with open(input_file, "r") as infile, open(output_file, "w") as out:
        for line in infile:
            topic_id, doc_id, *_ = line.split()

            query, description = topic_id_to_query[topic_id]
            passage = read_document_by_id(doc_id, root)

            if passage == "":
                print(f"Document not found: {topic_id} {doc_id}")
                out.write(f"{topic_id} {doc_id} L0\n")
                continue

            score = assess_relevance(model, passage, query, description)
            out.write(f"{topic_id} {doc_id} L{score}\n")

            print(topic_id, doc_id, score, sep=" | ")


def main(args):
    process_qrels(
        input_file=args.input,
        output_file=args.output,
        query_xml=args.query_xml,
        root=args.root,
        model=args.model,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run LLM-based QRELS relevance assessment.")
    parser.add_argument("--root", default="/home/shared/cikm2025/ntcir15/", help="ClueWeb12 root path")
    parser.add_argument("--input", default="../data/manual_easy.qrels", help="Input QRELS file")
    parser.add_argument("--output", default="../data/qwen_easy.qrels", help="Output QRELS file")
    parser.add_argument("--query_xml", default="../data/www2www3topics-E.xml", help="Query XML file")
    parser.add_argument("--model", default="qwen2.5:72b-instruct-q5_K_M", help="Model name for Ollama")

    args = parser.parse_args()
    main(args)
