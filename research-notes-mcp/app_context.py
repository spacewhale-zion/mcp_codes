
from dataclasses import dataclass
from services.note_service import NoteService
import logging
from collections.abc import AsyncGenerator as AsyncG
from contextlib import asynccontextmanager
from mcp.server import MCPServer

from database.connection import initialize_database
from repositories.note_repository import NoteRepository

logger=logging.getLogger(__name__)

@dataclass
class AppContext:
    note_service: NoteService
    

@asynccontextmanager
async def app_lifespan(server: MCPServer)-> AsyncG[AppContext,None]:
    
    logger.info("Initializing database...")
    initialize_database()
    note_repository = NoteRepository()
    note_service = NoteService(note_repository)
    app_context = AppContext(note_service=note_service)
    logger.info("Research Notes MCP Server initialized")
    try:
        yield app_context
        
    finally:
        logger.info("Research Notes MCP Server shutting down")
    
    