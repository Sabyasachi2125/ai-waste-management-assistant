"""
RAG System using FAISS for Waste Management Knowledge Retrieval
Retrieves relevant information from knowledge base documents
"""

import os
import numpy as np
from typing import List, Dict, Tuple
import faiss
from sentence_transformers import SentenceTransformer


class WasteRAG:
    def __init__(self, data_directory: str = "../data"):
        """
        Initialize the RAG system with FAISS indexing
        
        Args:
            data_directory: Path to directory containing knowledge base files
        """
        self.data_directory = data_directory
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Load and index the knowledge base
        self._load_knowledge_base()
        self._build_index()
    
    def _load_knowledge_base(self):
        """Load all text files from the data directory"""
        print("Loading knowledge base documents...")
        
        # Document types and their corresponding files
        doc_types = {
            "recycling_rules": "recycling_rules.txt",
            "waste_categories": "waste_categories.txt", 
            "environmental_impact": "environmental_impact.txt"
        }
        
        for doc_type, filename in doc_types.items():
            file_path = os.path.join(self.data_directory, filename)
            
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                # Split content into sections/chunks
                sections = self._split_document(content, doc_type)
                
                for section_title, section_content in sections:
                    self.documents.append(section_content.strip())
                    self.metadata.append({
                        'doc_type': doc_type,
                        'section': section_title,
                        'source_file': filename
                    })
            else:
                print(f"Warning: File {filename} not found")
        
        print(f"Loaded {len(self.documents)} document chunks")
    
    def _split_document(self, content: str, doc_type: str) -> List[Tuple[str, str]]:
        """
        Split document content into logical sections
        
        Args:
            content: Full document content
            doc_type: Type of document
            
        Returns:
            List of (section_title, section_content) tuples
        """
        sections = []
        
        # Split by headers (## or ###)
        lines = content.split('\n')
        current_section = ""
        current_title = "General Information"
        
        for line in lines:
            line = line.strip()
            
            # Check for section headers
            if line.startswith('## ') or line.startswith('### '):
                # Save previous section if it exists
                if current_section.strip():
                    sections.append((current_title, current_section))
                
                # Start new section
                current_title = line.replace('## ', '').replace('### ', '')
                current_section = ""
            elif line:  # Non-empty line
                current_section += line + "\n"
        
        # Add final section
        if current_section.strip():
            sections.append((current_title, current_section))
        
        return sections
    
    def _build_index(self):
        """Build FAISS index from document embeddings"""
        print("Building FAISS index...")
        
        # Generate embeddings for all documents
        embeddings = self.model.encode(self.documents)
        
        # Convert to float32 for FAISS
        embeddings = np.array(embeddings).astype('float32')
        
        # Build FAISS index
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatL2(dimension)
        self.index.add(embeddings)
        
        print(f"FAISS index built with {len(self.documents)} documents")
    
    def retrieve_relevant_info(self, query: str, top_k: int = 3) -> List[Dict]:
        """
        Retrieve most relevant documents for a given query
        
        Args:
            query: User query about waste management
            top_k: Number of top documents to retrieve
            
        Returns:
            List of dictionaries containing relevant information
        """
        # Generate query embedding
        query_embedding = self.model.encode([query])
        query_embedding = np.array(query_embedding).astype('float32')
        
        # Search index
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Collect results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):  # Valid index
                results.append({
                    'content': self.documents[idx],
                    'metadata': self.metadata[idx],
                    'similarity_score': float(1 / (1 + distances[0][i])),  # Convert distance to similarity
                    'rank': i + 1
                })
        
        return results
    
    def get_category_specific_info(self, category: str, info_type: str = "rules") -> List[Dict]:
        """
        Get information specific to a waste category
        
        Args:
            category: Waste category (e.g., "plastic", "organic", "electronic")
            info_type: Type of information to retrieve ("rules", "impact", "categories")
            
        Returns:
            List of relevant documents
        """
        # Map categories to search terms
        category_mapping = {
            "organic": ["organic", "compost", "food", "biodegradable", "kitchen"],
            "plastic": ["plastic", "bottle", "container", "packaging"],
            "paper": ["paper", "cardboard", "newspaper", "magazine"],
            "metal": ["metal", "aluminum", "steel", "tin", "can"],
            "glass": ["glass", "bottle", "jar"],
            "electronic": ["electronic", "battery", "computer", "phone", "e-waste"],
            "hazardous": ["hazardous", "chemical", "paint", "pesticide", "medical"],
            "textile": ["clothing", "textile", "fabric", "shirt", "pants"]
        }
        
        search_terms = category_mapping.get(category.lower(), [category.lower()])
        
        # Build query combining category and info type
        query_parts = search_terms + [info_type]
        query = " ".join(query_parts)
        
        return self.retrieve_relevant_info(query, top_k=2)


# Example usage and testing
if __name__ == "__main__":
    # Test the RAG system
    rag = WasteRAG("../data")
    
    # Test queries
    test_queries = [
        "How should I dispose of plastic bottles?",
        "What are the benefits of composting organic waste?",
        "Where do batteries go for recycling?",
        "Environmental impact of improper waste disposal"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 50)
        results = rag.retrieve_relevant_info(query, top_k=2)
        
        for result in results:
            print(f"Document Type: {result['metadata']['doc_type']}")
            print(f"Section: {result['metadata']['section']}")
            print(f"Similarity Score: {result['similarity_score']:.3f}")
            print(f"Content Preview: {result['content'][:200]}...")
            print()