"""Test script to verify agent tools are working"""
import sys
sys.path.insert(0, 'src')

from agent import Assistant

# Create assistant instance
assistant = Assistant()

# Check if tools are registered
print("===== Agent Tools Test =====")
print(f"Agent instructions preview: {assistant.instructions[:100]}...")
print(f"\nChecking for function tools...")

# List all methods that might be tools
import inspect
methods = inspect.getmembers(assistant, predicate=inspect.ismethod)
print(f"\nAgent methods count: {len(methods)}")

# Check specifically for our tools
tool_names = ['browse_products', 'place_order', 'get_recent_order']
for tool_name in tool_names:
    has_tool = hasattr(assistant, tool_name)
    print(f"  - {tool_name}: {'✓ Found' if has_tool else '✗ Missing'}")
    if has_tool:
        method = getattr(assistant, tool_name)
        # Check if it has the function_tool decorator metadata
        print(f"    Method type: {type(method)}")
        
print("\n===== Test Complete =====")
