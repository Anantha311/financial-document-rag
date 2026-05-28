from retrieval.BS_Classifier import BalanceSheet
from ratio_map import Ratio
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
import os
import json








pdf_name = "report_test0.pdf"

question = "quick ratio"
ratio = Ratio()
query_list_numerator = None
query_list_denominator = None

for a , b in ratio.map.items():
   if a == question:
      for place, items in b.items():
         if place == 'Numerator':
            query_list_numerator = items
         elif place == 'Denominator':
            query_list_denominator = items






bs = BalanceSheet(pdf_name)

# bs_documents = bs.get_relevant_documents(query_list_numerator)

# def format_docs(docs):
#     return "\n\n".join(doc.page_content for doc in docs)

# context = format_docs(bs_documents)

# print(context)


# NOW BUILD THE STORAGE PART NICELY