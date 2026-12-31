from database.connection import get_connection


def verify_database():
    connection = get_connection()
    
    try:
        tables= connection.execute(""" 
           select name from sqlite_master where type='table';""").fetchall()
        
        print("Available tables in the database:")
    
        for table in tables:
            print(table["name"])
    
        columns = connection.execute(
            "PRAGMA table_info(notes);"
            ).fetchall()
        
        column_names=set()
    
        for column in columns:
            print(column["name"])
            column_names.add(column["name"])
        
        required_columns = {"id", "title", "content", "tags", "created_at", "updated_at"}
    
        assert required_columns.issubset(column_names), (
            f"Missing columns: {required_columns - column_names}"
            )
    
        print("\nAll required columns are present in the table.")
    
    finally :
        connection.close()
        
    
if __name__ == "__main__":
    verify_database()
    