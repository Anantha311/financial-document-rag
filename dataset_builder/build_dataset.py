from langchain_community.document_loaders import PyPDFLoader
import pandas as pd
from collections import Counter
import json



pdf_paths = [
    "data_annual_reports/full_annual_reports/report0.pdf",
    "data_annual_reports/full_annual_reports/report1.pdf",
    "data_annual_reports/full_annual_reports/report2.pdf",
    "data_annual_reports/full_annual_reports/report3.pdf",
    "data_annual_reports/full_annual_reports/report4.pdf",
    "data_annual_reports/full_annual_reports/report5.pdf",
    "data_annual_reports/full_annual_reports/report6.pdf",
    "data_annual_reports/full_annual_reports/report7.pdf",
    "data_annual_reports/full_annual_reports/report8.pdf",
    "data_annual_reports/full_annual_reports/report9.pdf"
    ]

all_docs = []

for path in pdf_paths:
    loader = PyPDFLoader(path)
    docs = loader.load()
    all_docs.append(docs)

for i, docs in enumerate(all_docs):
    print(f"Report {i}: {len(docs)} pages")

balance_sheet_pages = {
    0: [97,139],
    1: [209, 283],
    2: [68],
    3: [313,403],
    4: [243,244,353,354],
    5: [305,397],
    6: [167,215],
    7: [307,431],
    8: [317,425],
    9: [69,129]
}

income_statement_pages = {
    0: [97,139],
    1: [210, 284],
    2: [67],
    3: [314,404],
    4: [245,246,355,356],
    5: [306,398],
    6: [168,216],
    7: [308,309,432],
    8: [318,426],
    9: [7,130]
   
}

cashflow_pages = {
    0: [98,140],
    1: [212, 287, 288],
    2: [70],
    3: [316,317,406,407],
    4: [248,249,359,360],
    5: [309,310,401,402],
    6: [169,170,217,218],
    7: [310,311,433,434],
    8: [319,320,427,428],
    9: [74,75,134,135]
}

other_pages = {
    0: [100,101,145,148],
    1: [211, 215, 316, 324],
    2: [85,90],
    3: [323,330,426,427],
    4: [255,263,378,381],
    5: [326,331,424,434],
    6: [173,175,230,234],
    7: [324,330,464,481],
    8: [333,68,441,466],
    9: [92,96,150,163]
   
}

dataset = []

def add_pages(page_dict, label):
    for report_idx, pages in page_dict.items():
        docs = all_docs[report_idx]
        for p in pages:
            dataset.append({
                "text": docs[p].page_content,
                "label": label,
                "page": p,
                "report": report_idx
            })


add_pages(balance_sheet_pages, "balance_sheet")
add_pages(income_statement_pages, "income_statement")
add_pages(cashflow_pages, "cash_flow")
add_pages(other_pages, "other")

print(len(dataset))



print(Counter([d["label"] for d in dataset]))

texts = [d["text"] for d in dataset]
labels = [d["label"] for d in dataset]

df = pd.DataFrame(dataset)

df.to_csv("financial_pages_dataset.csv", index=False)


with open("financial_pages_dataset.jsonl", "w") as f:
    for item in dataset:
        f.write(json.dumps(item) + "\n")
