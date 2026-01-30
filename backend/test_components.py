"""Test script to verify all components work correctly"""

def test_rag():
    print("Testing RAG system...")
    try:
        from rag import WasteRAG
        rag = WasteRAG('../data')
        results = rag.retrieve_relevant_info("plastic bottle recycling", top_k=2)
        print(f"✓ RAG system working - found {len(results)} relevant documents")
        return True
    except Exception as e:
        print(f"✗ RAG system failed: {e}")
        return False

def test_granite():
    print("Testing Granite interface...")
    try:
        from granite_interface import GraniteInterface
        granite = GraniteInterface()
        response = granite.generate_response("How should I recycle plastic bottles?")
        print(f"✓ Granite interface working - generated response: {response[:50]}...")
        return True
    except Exception as e:
        print(f"✗ Granite interface failed: {e}")
        return False

def test_scoring():
    print("Testing scoring system...")
    try:
        from scoring import ScoringSystem
        scorer = ScoringSystem()
        result = scorer.calculate_points('plastic bottle', 'plastic', True, 'recycled', 'test_user')
        print(f"✓ Scoring system working - earned {result['points_earned']} points")
        return True
    except Exception as e:
        print(f"✗ Scoring system failed: {e}")
        return False

def test_agent():
    print("Testing waste agent...")
    try:
        from agent import WasteAgent
        agent = WasteAgent()
        result = agent.analyze_waste("plastic water bottle", "urban", "test_user")
        print(f"✓ Waste agent working - analyzed {result['waste_item']} as {result['category']}")
        return True
    except Exception as e:
        print(f"✗ Waste agent failed: {e}")
        return False

def main():
    print("=" * 50)
    print("AI Waste Management System - Component Tests")
    print("=" * 50)
    
    tests = [
        ("RAG System", test_rag),
        ("Granite Interface", test_granite),
        ("Scoring System", test_scoring),
        ("Waste Agent", test_agent)
    ]
    
    passed = 0
    total = len(tests)
    
    for name, test_func in tests:
        print(f"\n{name}:")
        if test_func():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} components working")
    
    if passed == total:
        print("🎉 All components working! System is ready to use.")
        print("\nNext steps:")
        print("1. Run 'python main.py' to start the backend server")
        print("2. Open 'frontend/index.html' in your browser")
        print("3. Start analyzing waste items!")
    else:
        print("⚠️  Some components failed. Check the errors above.")

if __name__ == "__main__":
    main()