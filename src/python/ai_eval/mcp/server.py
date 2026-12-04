"""MCP Server implementation for AI EVAL"""
import json
from typing import Any
from datetime import datetime
from mcp.server import Server
from mcp.types import Tool, TextContent

from ..pipeline import NeSyPipeline

# Global stats tracker
mcp_stats = {
    "total_calls": 0,
    "calls_by_tool": {},
    "last_call": None,
    "started_at": datetime.now().isoformat()
}

def track_call(tool_name: str):
    """Track MCP tool invocation"""
    mcp_stats["total_calls"] += 1
    mcp_stats["calls_by_tool"][tool_name] = mcp_stats["calls_by_tool"].get(tool_name, 0) + 1
    mcp_stats["last_call"] = {
        "tool": tool_name,
        "timestamp": datetime.now().isoformat()
    }


# Create MCP server instance
mcp_server = Server("ai-eval-nesyops")

# Initialize pipeline
pipeline = NeSyPipeline(domain="general")

@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools"""
    return [
        Tool(
            name="evaluate",
            description="Evaluate an LLM response using neuro-symbolic verification",
            inputSchema={
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The question that was asked"
                    },
                    "response": {
                        "type": "string",
                        "description": "The LLM response to evaluate"
                    },
                    "context": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional context passages for grounding"
                    },
                    "domain": {
                        "type": "string",
                        "description": "Domain for evaluation (finance, legal, medical, etc.)",
                        "default": "general"
                    }
                },
                "required": ["question", "response"]
            }
        ),
        Tool(
            name="batch_evaluate",
            description="Evaluate multiple question-response pairs",
            inputSchema={
                "type": "object",
                "properties": {
                    "evaluations": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "question": {"type": "string"},
                                "response": {"type": "string"},
                                "context": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                }
                            },
                            "required": ["question", "response"]
                        }
                    },
                    "domain": {
                        "type": "string",
                        "default": "general"
                    }
                },
                "required": ["evaluations"]
            }
        ),
        Tool(
            name="check_compliance",
            description="Check EU AI Act and GDPR compliance",
            inputSchema={
                "type": "object",
                "properties": {
                    "response": {
                        "type": "string",
                        "description": "Text to check for compliance"
                    },
                    "use_case": {
                        "type": "string",
                        "description": "Use case category (ai_evaluation, chatbot, etc.)",
                        "default": "ai_evaluation"
                    }
                },
                "required": ["response"]
            }
        ),
        Tool(
            name="get_audit_trail",
            description="Retrieve the immutable audit chain",
            inputSchema={
                "type": "object",
                "properties": {
                    "format": {
                        "type": "string",
                        "enum": ["json", "text"],
                        "default": "json"
                    }
                }
            }
        )
    ]

@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
    """Handle tool calls"""
    
    track_call(name)
    
    if name == "evaluate":
        result = pipeline.evaluate(
            question=arguments["question"],
            response=arguments["response"],
            context=arguments.get("context", []),
            domain=arguments.get("domain", "general")
        )
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "batch_evaluate":
        results = []
        for eval_item in arguments["evaluations"]:
            result = pipeline.evaluate(
                question=eval_item["question"],
                response=eval_item["response"],
                context=eval_item.get("context", []),
                domain=arguments.get("domain", "general")
            )
            results.append(result)
        return [TextContent(
            type="text",
            text=json.dumps(results, indent=2)
        )]
    
    elif name == "check_compliance":
        compliance = pipeline.compliance.check(
            use_case=arguments.get("use_case", "ai_evaluation"),
            payload=arguments["response"]
        )
        return [TextContent(
            type="text",
            text=json.dumps({
                "risk_class": int(compliance.risk_class),
                "rgpd_compliant": compliance.rgpd_compliant,
                "issues": list(compliance.issues),
                "explanation": compliance.explanation
            }, indent=2)
        )]
    
    elif name == "get_audit_trail":
        if arguments.get("format") == "text":
            return [TextContent(
                type="text",
                text=f"Audit chain size: {pipeline.audit_chain.size}"
            )]
        else:
            return [TextContent(
                type="text",
                text=pipeline.audit_chain.to_json()
            )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")

if __name__ == "__main__":
    import asyncio
    from mcp.server.stdio import stdio_server
    
    async def main():
        async with stdio_server() as (read_stream, write_stream):
            await mcp_server.run(
                read_stream,
                write_stream,
                mcp_server.create_initialization_options()
            )
    
    asyncio.run(main())
