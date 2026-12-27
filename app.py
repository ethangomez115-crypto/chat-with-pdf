"""Local PDF Q&A using Streamlit, pypdf and Ollama."""
import re
import requests
import streamlit as st
from pypdf import PdfReader

OLLAMA_URL="http://localhost:11434/api/chat"
DEFAULT_MODEL="llama3.2"
CHUNK_SIZE=1800
st.set_page_config(page_title="Chat With PDF",page_icon="📄",layout="wide")
st.title("📄 Chat With PDF")
st.caption("Ask questions about a PDF using a locally running Ollama model.")
with st.sidebar:
 st.header("Settings"); model=st.text_input("Ollama model",DEFAULT_MODEL)
 st.info("Start Ollama locally and download the selected model first.")
def chunks(text,size=CHUNK_SIZE):
 words=text.split(); out=[]; current=[]; count=0
 for word in words:
  if count+len(word)+1>size and current:out.append(" ".join(current));current=[];count=0
  current.append(word);count+=len(word)+1
 if current:out.append(" ".join(current))
 return out
def relevant(question,parts,limit=4):
 terms=set(re.findall(r"[a-zA-Z0-9]{3,}",question.lower()))
 scored=[]
 for i,part in enumerate(parts):
  words=set(re.findall(r"[a-zA-Z0-9]{3,}",part.lower())); score=len(terms&words)
  if score:scored.append((score,i,part))
 scored.sort(reverse=True)
 return [x[2] for x in scored[:limit]] or parts[:limit]
def ask(question,context,model_name):
 prompt=("Answer using only the document excerpts below. If the answer is absent, say so. "
 "Cite page numbers when available.\n\nDOCUMENT EXCERPTS:\n"+context+"\n\nQUESTION: "+question)
 response=requests.post(OLLAMA_URL,json={"model":model_name,"stream":False,"messages":[{"role":"user","content":prompt}]},timeout=180)
 response.raise_for_status();return response.json()["message"]["content"]
upload=st.file_uploader("Upload a PDF",type=["pdf"])
if upload:
 try:
  reader=PdfReader(upload); pages=[]
  for number,page in enumerate(reader.pages,1):
   text=page.extract_text() or ""
   if text.strip():pages.append(f"[Page {number}]\n{text}")
  full="\n\n".join(pages)
  if not full.strip():st.error("No selectable text found. Scanned image-only PDFs need OCR, which is not included.");st.stop()
  parts=chunks(full);st.success(f"Loaded {len(reader.pages)} pages and prepared {len(parts)} chunks.")
  with st.expander("Preview extracted text"):st.text(full[:5000])
  if "messages" not in st.session_state:st.session_state.messages=[]
  for msg in st.session_state.messages:
   with st.chat_message(msg["role"]):st.markdown(msg["content"])
  question=st.chat_input("Ask something about this PDF…")
  if question:
   st.session_state.messages.append({"role":"user","content":question})
   with st.chat_message("user"):st.markdown(question)
   with st.chat_message("assistant"):
    with st.spinner("Reading the document…"):
     try:answer=ask(question,"\n\n".join(relevant(question,parts)),model.strip() or DEFAULT_MODEL)
     except requests.RequestException as exc:answer=f"Could not reach Ollama. Check that it is running and the model is installed. Details: {exc}"
     st.markdown(answer)
   st.session_state.messages.append({"role":"assistant","content":answer})
 except Exception as exc:st.error(f"Could not read this PDF: {exc}")
else:st.info("Upload a PDF to begin. This app is designed for local use.")
