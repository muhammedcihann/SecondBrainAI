#!/usr/bin/env python3
"""
Additional Backend API Edge Case Testing for Multimodal RAG Application
Tests error handling, edge cases, and boundary conditions.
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

class EdgeCaseTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.timeout = 30
        self.test_results = []
        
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

    def test_invalid_folder_operations(self):
        """Test operations with invalid folder IDs"""
        try:
            # Test delete non-existent folder
            fake_id = "non-existent-folder-id"
            response = self.session.delete(f"{BACKEND_URL}/folders/{fake_id}")
            
            # Should handle gracefully (either 404 or 200 with appropriate message)
            if response.status_code in [200, 404]:
                self.log_result("Delete Non-existent Folder", True, 
                              f"Handled gracefully with status {response.status_code}")
            else:
                self.log_result("Delete Non-existent Folder", False, 
                              f"Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Delete Non-existent Folder", False, f"Error: {str(e)}")

    def test_invalid_file_operations(self):
        """Test operations with invalid file IDs"""
        try:
            # Test delete non-existent file
            fake_id = "non-existent-file-id"
            response = self.session.delete(f"{BACKEND_URL}/files/{fake_id}")
            
            # Should handle gracefully
            if response.status_code in [200, 404]:
                self.log_result("Delete Non-existent File", True, 
                              f"Handled gracefully with status {response.status_code}")
            else:
                self.log_result("Delete Non-existent File", False, 
                              f"Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Delete Non-existent File", False, f"Error: {str(e)}")

    def test_empty_search_query(self):
        """Test search with empty query"""
        try:
            search_data = {
                "query": "",
                "folder_id": None,
                "top_k": 3
            }
            
            response = self.session.post(f"{BACKEND_URL}/search", 
                                       json=search_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                self.log_result("Empty Search Query", True, 
                              f"Handled empty query, returned {len(data.get('results', []))} results")
            else:
                self.log_result("Empty Search Query", False, 
                              f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Empty Search Query", False, f"Error: {str(e)}")

    def test_empty_chat_query(self):
        """Test chat with empty query"""
        try:
            chat_data = {
                "query": "",
                "folder_id": None
            }
            
            response = self.session.post(f"{BACKEND_URL}/chat", 
                                       json=chat_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                self.log_result("Empty Chat Query", True, 
                              f"Handled empty chat query, response length: {len(data.get('response', ''))}")
            else:
                self.log_result("Empty Chat Query", False, 
                              f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Empty Chat Query", False, f"Error: {str(e)}")

    def test_invalid_json_requests(self):
        """Test endpoints with malformed JSON"""
        try:
            # Test folder creation with invalid JSON
            response = self.session.post(f"{BACKEND_URL}/folders", 
                                       data="invalid json",
                                       headers={"Content-Type": "application/json"})
            
            # Should return 422 (validation error) or 400 (bad request)
            if response.status_code in [400, 422]:
                self.log_result("Invalid JSON Request", True, 
                              f"Properly rejected invalid JSON with status {response.status_code}")
            else:
                self.log_result("Invalid JSON Request", False, 
                              f"Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Invalid JSON Request", False, f"Error: {str(e)}")

    def test_missing_required_fields(self):
        """Test requests with missing required fields"""
        try:
            # Test folder creation without name
            response = self.session.post(f"{BACKEND_URL}/folders", 
                                       json={},
                                       headers={"Content-Type": "application/json"})
            
            # Should return validation error
            if response.status_code == 422:
                self.log_result("Missing Required Fields", True, 
                              "Properly validated missing required fields")
            else:
                self.log_result("Missing Required Fields", False, 
                              f"Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Missing Required Fields", False, f"Error: {str(e)}")

    def test_large_search_top_k(self):
        """Test search with very large top_k value"""
        try:
            search_data = {
                "query": "test",
                "folder_id": None,
                "top_k": 10000  # Very large value
            }
            
            response = self.session.post(f"{BACKEND_URL}/search", 
                                       json=search_data,
                                       headers={"Content-Type": "application/json"})
            
            if response.status_code == 200:
                data = response.json()
                result_count = len(data.get('results', []))
                self.log_result("Large Top-K Search", True, 
                              f"Handled large top_k value, returned {result_count} results")
            else:
                self.log_result("Large Top-K Search", False, 
                              f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Large Top-K Search", False, f"Error: {str(e)}")

    def test_file_upload_without_folder(self):
        """Test file upload without specifying folder_id"""
        try:
            test_content = "Test content for upload without folder"
            files = {
                'file': ('test.txt', io.StringIO(test_content), 'text/plain')
            }
            # Missing folder_id in form data
            
            response = self.session.post(f"{BACKEND_URL}/files/upload", files=files)
            
            # Should return validation error
            if response.status_code == 422:
                self.log_result("Upload Without Folder", True, 
                              "Properly validated missing folder_id")
            else:
                self.log_result("Upload Without Folder", False, 
                              f"Unexpected status {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("Upload Without Folder", False, f"Error: {str(e)}")

    def test_cors_headers(self):
        """Test CORS headers are present"""
        try:
            response = self.session.options(f"{BACKEND_URL}/")
            
            # Check for CORS headers
            cors_headers = [
                'Access-Control-Allow-Origin',
                'Access-Control-Allow-Methods',
                'Access-Control-Allow-Headers'
            ]
            
            present_headers = [h for h in cors_headers if h in response.headers]
            
            if len(present_headers) >= 1:  # At least some CORS headers present
                self.log_result("CORS Headers", True, 
                              f"CORS headers present: {present_headers}")
            else:
                self.log_result("CORS Headers", False, 
                              f"No CORS headers found in response")
                
        except Exception as e:
            self.log_result("CORS Headers", False, f"Error: {str(e)}")

    def test_api_response_times(self):
        """Test API response times for performance"""
        try:
            start_time = time.time()
            response = self.session.get(f"{BACKEND_URL}/")
            end_time = time.time()
            
            response_time = (end_time - start_time) * 1000  # Convert to milliseconds
            
            if response.status_code == 200 and response_time < 5000:  # Less than 5 seconds
                self.log_result("API Response Time", True, 
                              f"Health check responded in {response_time:.2f}ms")
            else:
                self.log_result("API Response Time", False, 
                              f"Slow response: {response_time:.2f}ms or failed request")
                
        except Exception as e:
            self.log_result("API Response Time", False, f"Error: {str(e)}")

    def run_edge_case_tests(self):
        """Run all edge case tests"""
        print("=" * 80)
        print("MULTIMODAL RAG BACKEND API EDGE CASE TESTING")
        print("=" * 80)
        print(f"Testing backend at: {BACKEND_URL}")
        print()
        
        self.test_invalid_folder_operations()
        self.test_invalid_file_operations()
        self.test_empty_search_query()
        self.test_empty_chat_query()
        self.test_invalid_json_requests()
        self.test_missing_required_fields()
        self.test_large_search_top_k()
        self.test_file_upload_without_folder()
        self.test_cors_headers()
        self.test_api_response_times()
        
        # Summary
        print("=" * 80)
        print("EDGE CASE TEST SUMMARY")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Edge Case Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        print()
        
        if failed_tests > 0:
            print("FAILED EDGE CASE TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['details']}")
            print()
        
        return passed_tests, failed_tests

if __name__ == "__main__":
    tester = EdgeCaseTester()
    passed, failed = tester.run_edge_case_tests()
    
    # Exit with error code if any tests failed
    sys.exit(0 if failed == 0 else 1)