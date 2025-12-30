#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Multimodal RAG Application
Tests all endpoints systematically with proper error handling and reporting.
"""

import requests
import json
import io
import os
import sys
from typing import Dict, Any, Optional
import time

# Backend URL from frontend environment
BACKEND_URL = "https://4f3316e2-b3a6-440b-9ff2-fa6efe1e611c.preview.emergentagent.com/api"

class BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = 30
        self.test_results = []
        self.created_folder_id = None
        self.uploaded_file_id = None
        
    def log_result(self, test_name: str, success: bool, details: str, response_data: Any = None):
        """Log test result with details"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "response_data": response_data,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        if response_data and not success:
            print(f"   Response: {response_data}")
        print()

    def test_health_check(self):
        """Test GET /api/ - Health check endpoint"""
        try:
            response = self.session.get(f"{BACKEND_URL}/")
            
            if response.status_code == 200:
                data = response.json()
                expected_message = "Multimodal RAG API"
                expected_status = "running"
                
                if data.get("message") == expected_message and data.get("status") == expected_status:
                    self.log_result("Health Check", True, 
                                  f"API is running correctly. Response: {data}", data)
                else:
                    self.log_result("Health Check", False, 
                                  f"Unexpected response format. Expected message='{expected_message}' and status='{expected_status}'", data)
            else:
                self.log_result("Health Check", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Health Check", False, f"Connection error: {str(e)}")

    def test_create_folder(self):
        """Test POST /api/folders - Create folder"""
        try:
            folder_data = {"name": "Test RAG Folder"}
            response = self.session.post(f"{BACKEND_URL}/folders", 
                                       json=folder_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                # Handle both 'id' and '_id' field names
                folder_id = data.get("id") or data.get("_id")
                if folder_id and data.get("name") == folder_data["name"]:
                    self.created_folder_id = folder_id
                    self.log_result("Create Folder", True, 
                                  f"Folder created successfully with ID: {self.created_folder_id}", data)
                else:
                    self.log_result("Create Folder", False, 
                                  "Response missing required fields (id/_id, name)", data)
            else:
                self.log_result("Create Folder", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Create Folder", False, f"Request error: {str(e)}")

    def test_list_folders(self):
        """Test GET /api/folders - List all folders"""
        try:
            response = self.session.get(f"{BACKEND_URL}/folders")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    folder_count = len(data)
                    # Check if our created folder is in the list
                    found_test_folder = False
                    if self.created_folder_id:
                        found_test_folder = any(f.get("id") == self.created_folder_id or f.get("_id") == self.created_folder_id for f in data)
                    
                    details = f"Retrieved {folder_count} folders"
                    if found_test_folder:
                        details += f", including our test folder (ID: {self.created_folder_id})"
                    
                    self.log_result("List Folders", True, details, data)
                else:
                    self.log_result("List Folders", False, 
                                  "Response is not a list", data)
            else:
                self.log_result("List Folders", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("List Folders", False, f"Request error: {str(e)}")

    def test_upload_file(self):
        """Test POST /api/files/upload - Upload a text file"""
        if not self.created_folder_id:
            self.log_result("Upload File", False, "No folder available for upload (folder creation failed)")
            return
            
        try:
            # Create a test text file
            test_content = """This is a test document for the Multimodal RAG system.
            
It contains information about artificial intelligence, machine learning, and natural language processing.
The system should be able to extract this text and create embeddings for semantic search.

Key topics covered:
- Document processing and text extraction
- Embedding generation for semantic search
- RAG (Retrieval-Augmented Generation) implementation
- Multimodal content handling

This document will be used to test the upload, processing, and search functionality."""
            
            # Prepare file upload
            files = {
                'file': ('test_document.txt', io.StringIO(test_content), 'text/plain')
            }
            data = {
                'folder_id': self.created_folder_id
            }
            
            response = self.session.post(f"{BACKEND_URL}/files/upload", 
                                       files=files, data=data)
            
            if response.status_code == 200:
                response_data = response.json()
                if "file_id" in response_data and "message" in response_data:
                    self.uploaded_file_id = response_data["file_id"]
                    extracted_length = response_data.get("extracted_length", 0)
                    self.log_result("Upload File", True, 
                                  f"File uploaded successfully. ID: {self.uploaded_file_id}, "
                                  f"Extracted {extracted_length} characters", response_data)
                else:
                    self.log_result("Upload File", False, 
                                  "Response missing required fields", response_data)
            else:
                self.log_result("Upload File", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Upload File", False, f"Upload error: {str(e)}")

    def test_list_files(self):
        """Test GET /api/files - List files in folder"""
        if not self.created_folder_id:
            self.log_result("List Files", False, "No folder available for file listing")
            return
            
        try:
            response = self.session.get(f"{BACKEND_URL}/files", 
                                      params={"folder_id": self.created_folder_id})
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    file_count = len(data)
                    # Check if our uploaded file is in the list
                    found_test_file = False
                    if self.uploaded_file_id:
                        found_test_file = any(f.get("_id") == self.uploaded_file_id for f in data)
                    
                    details = f"Retrieved {file_count} files from folder {self.created_folder_id}"
                    if found_test_file:
                        details += f", including our test file (ID: {self.uploaded_file_id})"
                    
                    # Check file structure
                    if data and file_count > 0:
                        sample_file = data[0]
                        required_fields = ["_id", "folder_id", "name", "file_type", "created_at"]
                        missing_fields = [field for field in required_fields if field not in sample_file]
                        if missing_fields:
                            details += f". Warning: Missing fields in response: {missing_fields}"
                    
                    self.log_result("List Files", True, details, data)
                else:
                    self.log_result("List Files", False, 
                                  "Response is not a list", data)
            else:
                self.log_result("List Files", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("List Files", False, f"Request error: {str(e)}")

    def test_search_functionality(self):
        """Test POST /api/search - Search documents"""
        try:
            search_data = {
                "query": "artificial intelligence machine learning",
                "folder_id": self.created_folder_id,  # Can be None for global search
                "top_k": 3
            }
            
            response = self.session.post(f"{BACKEND_URL}/search", 
                                       json=search_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                if "results" in data:
                    results = data["results"]
                    result_count = len(results)
                    
                    details = f"Search returned {result_count} results"
                    
                    # Check result structure if we have results
                    if results:
                        sample_result = results[0]
                        required_fields = ["file_id", "file_name", "content", "similarity_score"]
                        missing_fields = [field for field in required_fields if field not in sample_result]
                        if missing_fields:
                            details += f". Warning: Missing fields in results: {missing_fields}"
                        else:
                            # Check if similarity scores are reasonable
                            scores = [r.get("similarity_score", 0) for r in results]
                            details += f". Similarity scores: {[round(s, 3) for s in scores]}"
                    
                    # Note about dummy embeddings
                    if result_count > 0:
                        details += " (Note: Using dummy embeddings due to placeholder API key)"
                    
                    self.log_result("Search Functionality", True, details, data)
                else:
                    self.log_result("Search Functionality", False, 
                                  "Response missing 'results' field", data)
            else:
                self.log_result("Search Functionality", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Search Functionality", False, f"Search error: {str(e)}")

    def test_chat_functionality(self):
        """Test POST /api/chat - Chat with RAG"""
        try:
            chat_data = {
                "query": "What information do you have about artificial intelligence?",
                "folder_id": self.created_folder_id  # Can be None for global chat
            }
            
            response = self.session.post(f"{BACKEND_URL}/chat", 
                                       json=chat_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ["response", "context_used", "sources"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if not missing_fields:
                    response_text = data["response"]
                    context_count = data["context_used"]
                    sources = data["sources"]
                    
                    # Check if this is the expected API key message
                    is_api_key_message = "GEMINI API KEY" in response_text and "ayarlanmadı" in response_text
                    
                    details = f"Chat response received. Context used: {context_count}, Sources: {len(sources)}"
                    if is_api_key_message:
                        details += " (Expected: API key not configured message)"
                    else:
                        details += f" Response length: {len(response_text)} chars"
                    
                    self.log_result("Chat Functionality", True, details, data)
                else:
                    self.log_result("Chat Functionality", False, 
                                  f"Response missing required fields: {missing_fields}", data)
            else:
                self.log_result("Chat Functionality", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Chat Functionality", False, f"Chat error: {str(e)}")

    def test_delete_file(self):
        """Test DELETE /api/files/{file_id} - Delete a file"""
        if not self.uploaded_file_id:
            self.log_result("Delete File", False, "No file available for deletion (upload failed)")
            return
            
        try:
            response = self.session.delete(f"{BACKEND_URL}/files/{self.uploaded_file_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("Delete File", True, 
                                  f"File {self.uploaded_file_id} deleted successfully", data)
                    # Clear the file ID since it's deleted
                    self.uploaded_file_id = None
                else:
                    self.log_result("Delete File", False, 
                                  "Response missing success message", data)
            else:
                self.log_result("Delete File", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Delete File", False, f"Delete error: {str(e)}")

    def test_delete_folder(self):
        """Test DELETE /api/folders/{folder_id} - Delete a folder"""
        if not self.created_folder_id:
            self.log_result("Delete Folder", False, "No folder available for deletion (creation failed)")
            return
            
        try:
            response = self.session.delete(f"{BACKEND_URL}/folders/{self.created_folder_id}")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    self.log_result("Delete Folder", True, 
                                  f"Folder {self.created_folder_id} deleted successfully", data)
                    # Clear the folder ID since it's deleted
                    self.created_folder_id = None
                else:
                    self.log_result("Delete Folder", False, 
                                  "Response missing success message", data)
            else:
                self.log_result("Delete Folder", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Delete Folder", False, f"Delete error: {str(e)}")

    def test_chat_history(self):
        """Test GET /api/chat/history - Get chat history"""
        try:
            response = self.session.get(f"{BACKEND_URL}/chat/history")
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    history_count = len(data)
                    self.log_result("Chat History", True, 
                                  f"Retrieved {history_count} chat history entries", data)
                else:
                    self.log_result("Chat History", False, 
                                  "Response is not a list", data)
            else:
                self.log_result("Chat History", False, 
                              f"HTTP {response.status_code}: {response.text}", response.text)
                
        except Exception as e:
            self.log_result("Chat History", False, f"Request error: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests in sequence"""
        print("=" * 80)
        print("MULTIMODAL RAG BACKEND API TESTING")
        print("=" * 80)
        print(f"Testing backend at: {BACKEND_URL}")
        print()
        
        # Test sequence following the workflow
        self.test_health_check()
        self.test_create_folder()
        self.test_list_folders()
        self.test_upload_file()
        self.test_list_files()
        self.test_search_functionality()
        self.test_chat_functionality()
        self.test_chat_history()
        self.test_delete_file()
        self.test_delete_folder()
        
        # Summary
        print("=" * 80)
        print("TEST SUMMARY")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        print()
        
        if failed_tests > 0:
            print("FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['details']}")
            print()
        
        print("DETAILED RESULTS:")
        for result in self.test_results:
            status = "✅" if result["success"] else "❌"
            print(f"{status} {result['test']}: {result['details']}")
        
        return passed_tests, failed_tests

if __name__ == "__main__":
    tester = BackendTester()
    passed, failed = tester.run_all_tests()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)