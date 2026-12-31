import json
import sqlite3
from models.note import Note,NoteCreate,NoteUpdate
from database.connection import get_connection

class NoteRepository:
    @staticmethod
    def _row_to_note(row:sqlite3.Row)->Note:
        rows=dict(row)
        rows["tags"]=json.loads(rows["tags"])
        return Note.model_validate(rows)
    
    def  create(self,note:NoteCreate)->Note:
        
        connection=get_connection()
        
        try:
            serialized_tags=json.dumps(note.tags)
        
            cursor=connection.cursor()
            
            cursor.execute(
                "INSERT INTO notes (title,content,tags)VALUES(?,?,?)",
                (note.title,note.content,serialized_tags)
            )
            

            last_row_id=cursor.lastrowid
            row=cursor.execute("SELECT * FROM notes WHERE id=?",(last_row_id,)).fetchone()
            
            if row is None:
                raise RuntimeError("Failed to retrieve inserted note")
            
            inserted_note=self._row_to_note(row)
            
            connection.commit()
            return inserted_note
        
        except Exception:
            connection.rollback()
            raise 
        
        finally:
            connection.close()
            
            
    def get_by_id(self,note_id:int)->Note | None:
        connection=get_connection()
        
        try:
            cursor=connection.cursor()
            row=cursor.execute("SELECT * FROM notes WHERE id=?",(note_id,)).fetchone()
            if row is None:
                return None
            
            fetched_note=self._row_to_note(row)
            
            return fetched_note
            
            
        finally:
            connection.close()
        
    def get_all(self,limit:int=20,offset:int=0)->list[Note]:
        self.validate_pagination_params(limit, offset)

        
        connection=get_connection()
        try:
           cursor=connection.cursor()
           rows = cursor.execute(
            """
            SELECT * FROM notes
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset)
            ).fetchall()
          
           notes=[self._row_to_note(row) for row in rows]
           return notes
            
        finally:
            connection.close()
            
    def count(self)->int:
        connection=get_connection()
        try:
            cursor=connection.cursor()
            count= cursor.execute("SELECT COUNT(*) FROM notes").fetchone()[0]
            
            return count
        
        finally:
            connection.close()
            
    def update(self,note_id:int,note:NoteUpdate)->Note | None:
        update_fields=note.model_dump(exclude_unset=True,exclude_none=True)
        if not update_fields:
            return self.get_by_id(note_id)
        
        allowed_fields={"title","content","tags"}
        if not set(update_fields.keys()).issubset(allowed_fields):
            raise ValueError(f"Invalid fields for update: {set(update_fields.keys()) - allowed_fields}")
        
        if "tags" in update_fields:
            update_fields["tags"]=json.dumps(update_fields["tags"])
        
        set_clause=", ".join(f"{field}=?" for field in update_fields.keys())  
        query=f""" UPDATE notes SET {set_clause}, updated_at=CURRENT_TIMESTAMP WHERE id=? """
        
        params=(*update_fields.values(), note_id)
        
        connection=get_connection()
        try:
            cursor=connection.cursor()
            cursor.execute(query,params)
            if cursor.rowcount==0:
                return None
            
            updated_note=cursor.execute("SELECT * FROM notes WHERE id=?",(note_id,)).fetchone()
            
            if updated_note is None:
                raise RuntimeError("Failed to retrieve updated note")
            
            updated_note=self._row_to_note(updated_note)
            
            connection.commit()
        
            return updated_note
        
        except Exception:
            connection.rollback()
            raise
        
        finally:
            connection.close()
            
            
    def delete(self,note_id:int)->bool:
        connection=get_connection()
        try:
            cursor=connection.cursor()
            cursor.execute("DELETE FROM notes WHERE id=?",(note_id,))
            if cursor.rowcount==0:
                return False
            
            connection.commit()
            return True
        
        except Exception:
            connection.rollback()
            raise
        
        finally:
            connection.close()
            
    def search(self,query:str,limit:int=20,offset:int=0)->list[Note]:
        
        query=query.strip()
        if not query:
            raise ValueError("Search query cannot be empty")
        
        self.validate_pagination_params(limit, offset)

            
        query = (
            query.replace("\\", "\\\\")
         .replace("%", "\\%")
         .replace("_", "\\_")
        )
        
        params=(f"%{query}%", f"%{query}%", limit, offset)
        
        connection=get_connection()
        try:
            cursor=connection.cursor()
            
            
            
            rows=cursor.execute(
                """
                SELECT *
                FROM notes
                WHERE title LIKE ? ESCAPE '\\'
                     OR content LIKE ? ESCAPE '\\'
                ORDER BY id DESC
                LIMIT ? OFFSET ?
                """,
                params
            ).fetchall()
            
            notes=[self._row_to_note(row) for row in rows]
            return notes
        
        finally:
            connection.close()
            
    def filter_by_tag(self,tag:str,limit:int=20,offset:int=0)->list[Note]:
        
        tag=tag.strip()
        if not tag:
            raise ValueError("Tag cannot be empty")
        
        
            
        self.validate_pagination_params(limit, offset)

        connection=get_connection()
        try:
            cursor=connection.cursor()
            
            
            
            rows=cursor.execute(
               """
            SELECT *
            FROM notes
            WHERE EXISTS (
                SELECT 1
                FROM json_each(notes.tags)
                WHERE value = ?
            )
            ORDER BY id DESC
            LIMIT ? OFFSET ?
            """,
            (tag, limit, offset)
            ).fetchall()
            
            notes=[self._row_to_note(row) for row in rows]
            return notes
        
        finally:
            connection.close()
            
            
    def validate_pagination_params(self,limit:int,offset:int):
        
        if limit<=0 or limit>100:
            raise ValueError("Limit must be a positive integer")
        if offset<0:
            raise ValueError("Offset cannot be negative")

            
            
            

    
        
        
        