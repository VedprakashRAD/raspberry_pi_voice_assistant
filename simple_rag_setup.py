#!/usr/bin/env python3
"""
Simple RAG setup script for the Raspberry Pi Voice Assistant.
Indexes the company Q&A data for retrieval using a simplified approach.
"""

import json
import os
import pickle

def build_simple_index():
    """Build a simple index from company Q&A data."""
    print("Building simple index from company Q&A data...")
    
    # Load all JSON files in the dataset directory
    dataset_dir = os.path.join(os.path.dirname(__file__), 'dataset')
    all_data = []
    
    for filename in os.listdir(dataset_dir):
        if filename.endswith('.json'):
            file_path = os.path.join(dataset_dir, filename)
            print(f"Processing {filename}...")
            
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    # Handle both list of dicts and single dict formats
                    if isinstance(data, list):
                        all_data.extend(data)
                    elif isinstance(data, dict):
                        all_data.append(data)
            except json.JSONDecodeError:
                print(f"Warning: Could not parse {filename}")
            except Exception as e:
                print(f"Error processing {filename}: {e}")
    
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
    
    # Create a simple keyword-based index
    # For simplicity, we'll just store the data directly
    index_data = {
        'questions': questions,
        'answers': answers
    }
    
    # Save index and data
    index_path = os.path.join(os.path.dirname(__file__), 'qa_index_simple.pkl')
    
    with open(index_path, 'wb') as f:
        pickle.dump(index_data, f)
    
    print(f"Simple index built and saved to {index_path}")
    print(f"Questions indexed: {len(questions)}")

def search_simple_index(query, k=3):
    """Simple search function for testing."""
    index_path = os.path.join(os.path.dirname(__file__), 'qa_index_simple.pkl')
    
    if not os.path.exists(index_path):
        print("Index not found. Please run the setup first.")
        return []
    
    with open(index_path, 'rb') as f:
        index_data = pickle.load(f)
    
    questions = index_data['questions']
    answers = index_data['answers']
    
    # Simple keyword matching
    query_words = set(query.lower().split())
    scores = []
    
    for i, question in enumerate(questions):
        question_words = set(question.lower().split())
        # Calculate simple overlap score
        score = len(query_words.intersection(question_words))
        if score > 0:
            scores.append((score, i))
    
    # Sort by score and get top k
    scores.sort(reverse=True)
    top_indices = [idx for score, idx in scores[:k]]
    
    results = []
    for idx in top_indices:
        if idx < len(answers):
            results.append(answers[idx])
    
    return results

if __name__ == "__main__":
    build_simple_index()
    
    # Test search
    print("\nTesting search...")
    test_query = "What is the company mission?"
    results = search_simple_index(test_query)
    print(f"Query: {test_query}")
    print(f"Results: {results}")