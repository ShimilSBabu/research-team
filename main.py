from src.graph import build_graph
from src.utils import logging_config
from src.utils.config import FASTAPI_HOST, FASTAPI_PORT

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, WebSocketException
import uvicorn
from logging import getLogger
import asyncio
from langfuse.langchain import CallbackHandler
from langfuse import propagate_attributes

logger=getLogger(__name__)
app=FastAPI()
langfuse_handler=CallbackHandler()

config={
    "callbacks":[langfuse_handler]
}

print("=/"*30)

@app.get(path="/health_check")
async def health_check():
    logger.info("Performing health check.")
    return {"status": 200, "content":"Healthy"}

@app.websocket(path="/research")
async def main(websocket:WebSocket):

    await websocket.accept()

    research_topic=await websocket.receive_text()

    if not research_topic:
        return {
                "status": False, 
                "content":"Please enter an input for research."
            }
    logger.info(msg="Research team warming up.")
    graph=build_graph()
    logger.info(msg=f"Warmed up successfully.\nUser query: {research_topic}")
    initial_state={
        "query":{
            "query": research_topic
        }
    }
    logger.info(msg="Research starting.")
    researcher_agent_results_list=[]
    with propagate_attributes(
        user_id="test_user_1",
        session_id="test_session_1",
        metadata={
            "metadata_test_key_1": "metadata_test_value_1",
            "metadata_test_key_2": "metadata_test_value_2"
        },
        version="1.0.0",
        environment="dev",
        trace_name="Research Test Trace"
    ):
        async for chunk in graph.astream(input=initial_state, stream_mode="updates", config=config):
            logger.info(msg=f"streaming chunk ({type(chunk)}): {chunk}")
            answer=chunk[list(chunk.keys())[0]]["streaming_display"]
            if list(chunk.keys())[0]=="researcher":
                researcher_agent_results_list.extend(answer)
                combined_researcher_results="\n- ".join(researcher_agent_results_list)
                answer="- "+combined_researcher_results
            if list(chunk.keys())[0]=="fact_checker":
                researcher_agent_results_list=[]
            if answer:
                await websocket.send_json(data={"type": "data", "answer": answer})

    await websocket.send_json(data={"type": "Done"})

    # logger.info(msg=f"Received updated state after research.\n{updated_state}")
    logger.info(msg=f"Received updated state after research.")
    logger.info(msg="Research finished.")

    # status=updated_state["response"]["status"]
    # content=updated_state["response"]["content"]
    # logger.info(f"Final response.\n{content}")
    
    # asyncio.sleep(3)
    # await websocket.close()
    # return {
    #     "status": status, 
    #     "content":content if content else "Please try again."
    #     }


if __name__ == "__main__":
    # print("__main__"*30)
    import os
    uvicorn.run(
        app="main:app",
        host=os.getenv("FASTAPI_HOST", "0.0.0.0"),
        # port=os.getenv("FASTAPI_PORT","8080"),
        # use_colors=True,
        # reload=True
    )