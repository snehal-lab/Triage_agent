from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt,Command

class Refund(TypedDict):
    student: str
    amount: int
    approved: bool
    result:str

#Node 1:Prepare the refund request
def Prepare_refund(state:Refund):
    print(F"Preparing refund of ₹{state['amount']} for {state['student']}...")
    return {"result":"Waiting for human approval"}

#node 2 : Pause execution and ask a human for approval
def approval_gate(state: Refund):
    decision = interrupt({
        "message":"Approve this refund?",
        "student":state["student"],
        "amount": state["amount"],
    })
    return {"approved":decision}

#node 3 call simulated refund API only when approved 
def process_refund(state:Refund):
    if state["approved"] is True:
        #MOck API - no real money transfer
        print("MOCK REFUND API CALLED")
        return {"result":" Refund approved and simulated"}
    return {"Result":"Refund rejected"}

builder = StateGraph(Refund)
builder.add_node("prepare",Prepare_refund)
builder.add_node("approval",approval_gate)
builder.add_node("process",process_refund)
builder.add_edge(START,"prepare")
builder.add_edge("prepare","approval")
builder.add_edge("approval","process")
builder.add_edge("process",END)

graph = builder.compile(checkpointer=InMemorySaver())
confing = {"configurable":{"thread_id": "student-001"}}
request = {"student":"Rahul","amount":2000,"approved":False,"result":""}

#Start workflow (pauses ata approval_gate)
result = graph.invoke(request, config=confing)
print("Paued:",result["__interrupt__"])

#Collect human decision -only exact "approve" returns true
decision = input("Enter approve or reject ").strip().lower()
result = graph.invoke(Command(resume=(decision == "approve")),config=confing)
print(result)