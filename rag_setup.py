#!/usr/bin/env python3
"""
RAG setup script for the Raspberry Pi Voice Assistant.
Indexes the company Q&A data for retrieval.
"""

import json
import numpy as np
import faiss
import pickle
import os
from sentence_transformers import SentenceTransformer

def build_rag_index():
    """Build FAISS index from company Q&A data."""
    # Load all JSON files in the dataset directory
    dataset_dir = os.path.join(os.path.dirname(__file__), 'dataset')
    all_data = []
    
    for filename in os.listdir(dataset_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(dataset_dir, filename)
            with open(file_path, 'r') as f:
                try:
                    data = json.load(f)
                    # Handle both list of dicts and single dict formats
                    if isinstance(data, list):
                        all_data.extend(data)
                    elif isinstance(data, dict):
                        all_data.append(data)
                except json.JSONDecodeError:
                    print(f"Warning: Could not parse {filename}")
    
    if not all_data:
        print("No valid JSON data found in dataset directory")
        return
    
    # Extract questions and answers
    questions = []
    answers = []
    
    for item in all_data:
        if 'question' in item and 'answer' in item:
            questions.append(item['question'])
            answers.append(item['answer'])
        elif 'query' in item and 'response' in item:
            questions.append(item['query'])
            answers.append(item['response'])
    
    if not questions:
        print("No valid Q&A pairs found in JSON data")
        return
    
    print(f"Processing {len(questions)} Q&A pairs")
    
    # Create embeddings
    print("Creating embeddings...")
    embedder = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = embedder.encode(questions)
    
    # Build FAISS index
    print("Building FAISS index...")
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(np.array(embeddings))
    
    # Save index and data
    index_path = os.path.join(os.path.dirname(__file__), 'qa_index.faiss')
    data_path = os.path.join(os.path.dirname(__file__), 'qa_data.pkl')
    
    faiss.write_index(index, index_path)
    with open(data_path, 'wb') as f:
        pickle.dump({'questions': questions, 'answers': answers}, f)
    
    print(f"RAG index built and saved!")
    print(f"  - Index: {index_path}")
    print(f"  - Data: {data_path}")
    print(f"  - Questions indexed: {len(questions)}")

if __name__ == "__main__":
    build_rag_index()