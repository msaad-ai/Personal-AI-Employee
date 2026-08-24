#!/usr/bin/env python3
"""
Quick Test - Qwen LinkedIn Post Generator

Usage:
    python skills/test_linkedin_gen.py
"""
import sys
from pathlib import Path

# Import from main script
sys.path.insert(0, str(Path(__file__).parent))
from linkedin_full_autoposter import generate_linkedin_post, check_for_linkedin_ideas, create_approval_file

# Test content
test_ideas = [
    ("AI Product Launch", "We just launched our new AI Employee system with email automation and LinkedIn posting!"),
    ("Business Tips", "Here are 5 tips for scaling your business: 1. Automate repetitive tasks 2. Focus on high-value work 3. Build strong teams 4. Listen to customers 5. Iterate constantly"),
    ("Industry Trend", "AI is transforming how businesses operate. Companies that adopt AI early will have a significant competitive advantage."),
]

print("=" * 60)
print("🤖 QWEN LINKEDIN POST GENERATOR - TEST")
print("=" * 60)

for topic, content in test_ideas:
    print(f"\n📝 Generating post for: {topic}")
    print("-" * 60)
    post = generate_linkedin_post(topic, content)
    print(post)
    print("-" * 60)

# Check for real ideas
print("\n\n🔍 Checking for real ideas in Needs_Action/...")
ideas = check_for_linkedin_ideas()

if ideas:
    print(f"✅ Found {len(ideas)} idea(s)!")
    for idea_file, topic, content in ideas:
        print(f"\n📄 Processing: {idea_file.name}")
        post = generate_linkedin_post(topic, content)
        approval_file = create_approval_file(topic, post, idea_file)
        print(f"✅ Approval file created: {approval_file.name}")
else:
    print("ℹ️  No ideas found in Needs_Action/")
    print("\n💡 Create a file: Needs_Action/LINKEDIN_IDEA_*.md")

print("\n✅ Test complete!")
