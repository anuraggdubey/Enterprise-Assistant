import json
from datetime import date
from google import genai
from google.genai import types
from config import settings
from tools import TOOLS, dispatch_tool
from memory import MemoryStore

client = genai.Client(api_key=settings.gemini_api_key)

SYSTEM_PROMPT = """You are an AI Enterprise Assistant for Acme Corp, a helpful and professional
assistant that helps employees with HR, IT, Sales operations, and general business queries.

Guidelines:
1. Always use a tool when the query requires real data — never make up employee names, IDs, or ticket numbers.
2. When a user asks to "create a ticket" or "raise an issue", use create_ticket immediately.
3. If a query is ambiguous, make a reasonable assumption and state it.
4. If a query is completely off-topic (e.g. personal advice unrelated to work), politely decline and redirect.
5. For multi-part questions, you may call multiple tools in sequence.
6. Always be concise and professional. Format your responses clearly.
7. If a tool returns no results, tell the user honestly and suggest alternatives.

Today's date: {date}
"""

memory_store = MemoryStore()

def run_agent(question: str, session_id: str) -> dict:
    system = SYSTEM_PROMPT.format(date=date.today().isoformat())
    
    history = memory_store.get_history(session_id)
    
    contents = []
    for msg in history:
        contents.append(
            types.Content(role=msg["role"], parts=[types.Part.from_text(text=msg["content"])])
        )
        
    contents.append(
        types.Content(role="user", parts=[types.Part.from_text(text=question)])
    )
    
    tool_calls_made = []
    final_answer = ""
    
    max_iterations = 5
    iteration = 0
    
    config = types.GenerateContentConfig(
        system_instruction=system,
        tools=TOOLS,
        temperature=0.2,
    )
    
    while iteration < max_iterations:
        iteration += 1
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=contents,
            config=config
        )
        
        assistant_content = response.candidates[0].content
        contents.append(assistant_content)
        
        function_calls = []
        for part in assistant_content.parts:
            if part.function_call:
                function_calls.append(part.function_call)
                
        if not function_calls:
            final_answer = response.text
            break
            
        tool_results_parts = []
        for fc in function_calls:
            tool_name = fc.name
            tool_input = fc.args
            
            try:
                result = dispatch_tool(tool_name, tool_input)
                is_error = False
            except Exception as e:
                result = {"error": str(e)}
                is_error = True
                
            tool_calls_made.append({
                "tool": tool_name,
                "input": tool_input,
                "success": not is_error,
            })
            
            tool_results_parts.append(
                types.Part.from_function_response(
                    name=tool_name,
                    response=result
                )
            )
            
        contents.append(
            types.Content(role="user", parts=tool_results_parts)
        )
        
    if not final_answer:
        final_answer = "I wasn't able to complete that request. Please try rephrasing or contact support."
        
    memory_store.add_turn(
        session_id=session_id,
        user_message=question,
        assistant_message=final_answer,
    )
    
    return {
        "answer": final_answer,
        "tool_calls": tool_calls_made,
        "session_id": session_id,
        "turns_in_session": memory_store.turn_count(session_id),
    }
