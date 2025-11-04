#!/usr/bin/env python3
"""
Setup validation script for Document Q&A Agent
Checks environment variables and system requirements
"""

import os
import sys
from dotenv import load_dotenv

def check_environment():
    """Check if all required environment variables are set"""
    print("🔍 Checking environment variables...")
    
    load_dotenv()
    
    required_vars = [
        "GOOGLE_API_KEY",
        "PINECONE_API_KEY"
    ]
    
    optional_vars = [
        "PINECONE_ENVIRONMENT",
        "PINECONE_INDEX_NAME",
        "MODEL_NAME",
        "EMBEDDING_MODEL"
    ]
    
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
        else:
            print(f"✅ {var}: Set")
    
    for var in optional_vars:
        if os.getenv(var):
            print(f"✅ {var}: {os.getenv(var)}")
        else:
            print(f"⚠️  {var}: Using default")
    
    if missing_vars:
        print(f"\n❌ Missing required environment variables: {', '.join(missing_vars)}")
        print("Please set them in your .env file")
        return False
    
    print("\n✅ All required environment variables are set!")
    return True

def check_dependencies():
    """Check if all required packages are installed"""
    print("\n📦 Checking dependencies...")
    
    required_packages = [
        "fastapi",
        "uvicorn",
        "langchain",
        "langchain_google_genai",
        "pinecone",
        "langchain_pinecone",
        "pypdf",
        "python-docx",
        "python-dotenv"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == "python-docx":
                __import__("docx")
            elif package == "python-dotenv":
                __import__("dotenv")
            elif package == "langchain_google_genai":
                __import__("langchain_google_genai")
            elif package == "langchain_pinecone":
                __import__("langchain_pinecone")
            else:
                __import__(package.replace("-", "_"))
            print(f"✅ {package}: Installed")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package}: Not installed")
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("\n✅ All dependencies are installed!")
    return True

def check_directories():
    """Check if required directories exist"""
    print("\n📁 Checking directories...")
    
    directories = [
        "utils",
        "controllers",
        "models",
        "routers"
    ]
    
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ {directory}/: Exists")
        else:
            print(f"❌ {directory}/: Missing")
            return False
    
    print("\n✅ All required directories exist!")
    return True

def check_files():
    """Check if all required files exist"""
    print("\n📄 Checking required files...")
    
    required_files = [
        "config.py",
        "agent.py",
        "main.py",
        "requirements.txt",
        "utils/parser.py",
        "utils/embeddings.py",
        "utils/summarizer.py",
        "utils/tools.py"
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}: Exists")
        else:
            missing_files.append(file)
            print(f"❌ {file}: Missing")
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("\n✅ All required files exist!")
    return True

def test_api_keys():
    """Test API key connectivity"""
    print("\n🔑 Testing API connectivity...")
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            print("❌ Google API key not set")
            return False
        
        # Test Google API
        llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=api_key,
            temperature=0.1
        )
        
        test_response = llm.invoke("Hello, respond with 'API working'")
        if "API working" in str(test_response):
            print("✅ Google AI API: Working")
        else:
            print("⚠️  Google AI API: Response received but unexpected format")
        
    except Exception as e:
        print(f"❌ Google AI API: Error - {str(e)}")
        return False
    
    # Test Pinecone (without creating index)
    try:
        from pinecone import Pinecone
        
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        indexes = pc.list_indexes()
        print("✅ Pinecone API: Connected")
        
    except Exception as e:
        print(f"❌ Pinecone API: Error - {str(e)}")
        return False
    
    return True

def create_env_if_missing():
    """Create .env file if it doesn't exist"""
    if not os.path.exists(".env"):
        print("📝 Creating .env file from template...")
        if os.path.exists(".env.example"):
            import shutil
            shutil.copy(".env.example", ".env")
            print("✅ .env file created! Please edit it with your API keys.")
        else:
            print("❌ .env.example not found")
            return False
    return True

def main():
    """Main setup validation function"""
    print("🚀 Document Q&A Agent Setup Validation")
    print("=" * 50)
    
    all_good = True
    
    # Create .env if missing
    if not create_env_if_missing():
        all_good = False
    
    # Run all checks
    checks = [
        check_directories,
        check_files,
        check_dependencies,
        check_environment
    ]
    
    for check in checks:
        if not check():
            all_good = False
    
    # Test APIs only if environment is set up
    if all_good:
        if not test_api_keys():
            all_good = False
    
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 Setup validation successful!")
        print("You can now run: python main.py")
    else:
        print("❌ Setup validation failed!")
        print("Please fix the issues above and run this script again.")
        sys.exit(1)

if __name__ == "__main__":
    main()