#!/usr/bin/env python3
"""
Test script to verify Unicode handling in logger
"""

from utils.logger import setup_logger

# Test the logger with Unicode characters
logger = setup_logger("TestLogger")

print("Testing logger with Unicode characters...")

# Test various emoji characters
logger.info("🚀 Starting test...")
logger.info("✅ This is a success message")
logger.error("❌ This is an error message") 
logger.warning("⚠️ This is a warning message")
logger.info("🤖 Agent initialization")
logger.info("📁 Folder operations")
logger.info("💾 Save operations")

print("Test completed. If you see this message without Unicode errors, the fix worked!")