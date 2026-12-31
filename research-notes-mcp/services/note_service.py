from models.note import Note, NoteCreate, NoteUpdate
from repositories.note_repository import NoteRepository
from exceptions import NoteNotFoundError, InputValidationError, ConflictError

class NoteService:

    def __init__(self, repository: NoteRepository) -> None:

        self.repository = repository
        
    @staticmethod
    def _validate_pagination(page: int, page_size: int) -> None:

        if page <= 0:
            raise InputValidationError(
                "Page number must be a positive integer",
                field="page"
            )

        if not 1 <= page_size <= 100:
            raise InputValidationError(
                "Page size must be between 1 and 100",
                field="page_size"
            )
            
        offset = (page - 1) * page_size
        
        return offset
    
    @staticmethod
    def _validate_note_id(note_id: int) -> None:

        if note_id <= 0:
            raise InputValidationError(
            "Note ID must be a positive integer",
            field="note_id"
            )

    def create_note(self, note_create: NoteCreate) -> Note:

        created_note = self.repository.create(note_create)

        return created_note

    def get_note(self, note_id: int) -> Note:
        self._validate_note_id(note_id)
        if note_id <= 0:
            raise InputValidationError(
                "Note ID must be a positive integer",
                field="note_id"
            )

        fetched_note = self.repository.get_by_id(note_id)

        if fetched_note is None:
            raise NoteNotFoundError(note_id)

        return fetched_note

    def list_notes(
        self,
        page: int = 1,
        page_size: int = 20
    ) -> list[Note]:


        offset = self._validate_pagination(page, page_size)

        notes = self.repository.get_all(
            limit=page_size,
            offset=offset
        )

        return notes
    
    def update_note(self, note_id: int, note_update: NoteUpdate) -> Note:
        
        self._validate_note_id(note_id)
            
        update_fields= note_update.model_dump(exclude_unset=True)
        
        if not update_fields:
            raise InputValidationError(
                "No fields provided for update",
                field="note_update"
            )
            
        for field,values in update_fields.items():
            if values is None:
                raise InputValidationError(
                    f"{field} cannot be None",field=field)
                
        
        updated_note=self.repository.update(note_id,note_update)
        
        if updated_note is None:
            raise NoteNotFoundError(note_id)
        
        return updated_note
    
    
    def delete_note(self,note_id:int)->bool:
        
        self._validate_note_id(note_id)
        
        
        deleted=self.repository.delete(note_id)
        
        if not deleted:
            raise NoteNotFoundError(note_id)
        
        return True
        
    def search_notes(self, query: str, page: int = 1, page_size: int = 20) -> list[Note]:
        
        query = query.strip()
        
        if not query:
            raise InputValidationError(
                "Search query cannot be empty",
                field="query"
            )
            
            
        offset = self._validate_pagination(page, page_size)
        
        notes = self.repository.search(query, limit=page_size, offset=offset)
        
        return notes
                
    
    def filter_notes_by_tag(self, tag: str, page: int = 1, page_size: int = 20) -> list[Note]:
        
        tag = tag.strip()
        
        if not tag:
            raise InputValidationError(
                "Tag cannot be empty",
                field="tag"
            )
            
        offset = self._validate_pagination(page, page_size)
        
        notes = self.repository.filter_by_tag(tag, limit=page_size, offset=offset)
        
        return notes
        