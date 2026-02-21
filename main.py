import uvicorn
from app.api import Server

# Create FastAPI server object
api_server = Server()
app = api_server.server

def main()-> None:
    pass


if __name__=="__main__":
    uvicorn.run("main:app", host="127.0.0.1",port=8000, reload=True)
    main()