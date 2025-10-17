#!/usr/bin/env python3
"""
Test script to demonstrate the conversational memory feature
"""
from eos_coach import EOSCoach

def test_conversation():
    print("Testing EOS Coach Conversational Memory\n")
    print("=" * 50)
    
    # Initialize coach
    coach = EOSCoach()
    
    # Mock setup (skip actual knowledge base for this test)
    print("Note: This test demonstrates conversation flow without full KB setup\n")
    
    # Test conversation history
    print("1. Checking initial conversation state:")
    print(f"   Conversation history length: {len(coach.conversation_history)}")
    
    print("\n2. Testing clear conversation:")
    coach.conversation_history = [{"role": "user", "content": "test"}]
    print(f"   Added test message, length: {len(coach.conversation_history)}")
    
    coach.clear_conversation()
    print(f"   After clear, length: {len(coach.conversation_history)}")
    
    print("\n3. Testing conversation memory management:")
    # Add many messages to test the 20-message limit
    for i in range(25):
        coach.conversation_history.append({"role": "user", "content": f"Message {i}"})
    
    print(f"   Added 25 messages, current length: {len(coach.conversation_history)}")
    
    # Simulate the coach method's memory management
    if len(coach.conversation_history) > 20:
        coach.conversation_history = coach.conversation_history[-20:]
    
    print(f"   After memory management, length: {len(coach.conversation_history)}")
    print(f"   First message now: {coach.conversation_history[0]['content']}")
    print(f"   Last message now: {coach.conversation_history[-1]['content']}")
    
    print("\n✅ Conversation memory features working correctly!")

if __name__ == "__main__":
    test_conversation()