import asyncio

from mcp import Client
from mcp.types import TextContent, TextResourceContents

from server import mcp

async def main():
    
    async with Client(mcp) as client:
        
        # 1. Discover capabilities
        print("Capabilities:")
        print(client.server_capabilities)
        
        # 2. List tools
        
        tools = await client.list_tools()
        print("\nAvailable tools:")
        
        for tool in tools.tools:
            print(tool.name)
            
        # 3. Execute a tool
        
        result = await client.call_tool(
            "count_line",
            {
                "code": "def add(a, b):\n    return a + b"
            }
        )
        
        print("\nTool result:")
        
        if result.is_error:
            print("Tool execution failed")
            
        for block in result.content:
            if isinstance(block, TextContent):
                print(block.text)
                
        # 4. List resources
        
        resources=await client.list_resources()
        print("\nAvailable resource ")
        
        for resource in resources.resources:
            print(resource.uri)
            
        #5. List resource templates
        templates=await client.list_resource_templates()
        print("\nAvailable resource templates:")
        
        for template in templates.resource_templates:
            print(template.uri_template)
            
        # 6. Read a resource
        
        result= await client.read_resource("project://files/main.py")
        
        print("\nSource code:")
        
        for item in result.contents:
            if isinstance(item, TextResourceContents):
                print(item.text)
                
        # 7. List prompts
        
        prompts=await client.list_prompts()
        print("\nAvailable prompts:")
        
        for prompt in prompts.prompts:
            print(prompt.name)
            
        # 8. Retrieve a prompt
        
        result=await client.get_prompt(
            "review_code",
            {
                "language":"Python",
                "code":"def add(a,b):\n    return a+b"
            }
        )
        
        print("\nPrompt content:")
        
        for message in result.messages:
            if isinstance(message.content, TextContent):
                print(message.content.text)
                
                
if __name__ == "__main__":
    asyncio.run(main())
    
        
        
        
            
            
        
            
            
            
        
