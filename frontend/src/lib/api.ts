import type { ApiEnvelope, AuthSession, BackendHealth, PageResponse, Task, TaskInterpretation, UserSummary, PlannerPlanRequest, PlannerPlanResponse, KnowledgeDocument, KnowledgeAnswer, Conversation, ChatMessage, Memory, AgentRun, AgentWorker, MCPToolSummary } from "@/lib/types";
import type { ProductivityFeatures, MlMetrics, ProductivityPrediction, ProductivityExplanation, ProductivityDatasetSummary, ProductivityClusters } from "@/lib/ml-types";
export class ApiError extends Error { constructor(message: string, public readonly status: number) { super(message); this.name = "ApiError"; } }
async function request<T>(path: string, init?: RequestInit): Promise<T> {
 let response:Response; try { response=await fetch(path,{...init,credentials:"same-origin",cache:"no-store",headers:{...(typeof FormData!=="undefined"&&init?.body instanceof FormData?{}:{"Content-Type":"application/json"}),...init?.headers}}); } catch { throw new ApiError("The application server could not be reached.",0); }
 if(response.status===204) return undefined as T;
 const payload=await response.json().catch(()=>null) as ApiEnvelope<T>|{message?:string;detail?:string}|null;
 if(!response.ok){const message=payload&&typeof payload==="object"&&"message" in payload&&payload.message?payload.message:payload&&typeof payload==="object"&&"detail" in payload&&payload.detail?payload.detail:"Request failed ("+response.status+").";throw new ApiError(String(message),response.status);}
 if(payload&&typeof payload==="object"&&"data" in payload)return payload.data as T;
 if(payload===null)throw new ApiError("The server returned an empty or invalid response.",response.status);return payload as T;
}
export type TaskQuery={page?:number;size?:number;status?:string;priority?:string;sortBy?:string;direction?:"ASC"|"DESC"};
export type TaskInput={title:string;description?:string|null;priority:string;dueAt?:string|null};
export const api={
 backendHealth:()=>request<BackendHealth>("/api/health/backend"),
 login:(email:string,password:string)=>request<AuthSession>("/api/v1/auth/login",{method:"POST",body:JSON.stringify({email,password})}),
 register:(fullName:string,email:string,password:string)=>request<UserSummary>("/api/v1/auth/register",{method:"POST",body:JSON.stringify({fullName,email,password})}),
 logout:()=>request<{success:boolean}>("/api/v1/auth/logout",{method:"POST"}),
 me:()=>request<UserSummary>("/api/v1/users/me"),
 tasks:(query:TaskQuery={})=>{const params=new URLSearchParams();Object.entries({page:query.page??0,size:query.size??10,sortBy:query.sortBy??"createdAt",direction:query.direction??"DESC",status:query.status,priority:query.priority}).forEach(([k,v])=>{if(v!==undefined&&v!==""&&v!==null)params.set(k,String(v));});return request<PageResponse<Task>>("/api/v1/tasks?"+params.toString());},
 createTask:(task:TaskInput)=>request<Task>("/api/v1/tasks",{method:"POST",body:JSON.stringify(task)}),
 updateTask:(id:number,task:TaskInput&{status:string})=>request<Task>("/api/v1/tasks/"+id,{method:"PUT",body:JSON.stringify(task)}),
 updateTaskStatus:(id:number,status:string)=>request<Task>("/api/v1/tasks/"+id+"/status",{method:"PATCH",body:JSON.stringify({status})}),
 deleteTask:(id:number)=>request<void>("/api/v1/tasks/"+id,{method:"DELETE"}),
 interpretTask:(text:string)=>request<TaskInterpretation>("/api/v1/ai/task-interpretations",{method:"POST",body:JSON.stringify({text})}),
 createPlan:(plan:PlannerPlanRequest)=>request<PlannerPlanResponse>("/api/v1/planner/plan",{method:"POST",body:JSON.stringify(plan)}),
 knowledgeDocuments:()=>request<KnowledgeDocument[]>("/api/v1/knowledge/documents"),
 uploadKnowledgeDocument:(file:File)=>{const form=new FormData();form.append("file",file);return request<KnowledgeDocument>("/api/v1/knowledge/documents",{method:"POST",body:form});},
 deleteKnowledgeDocument:(id:number)=>request<void>("/api/v1/knowledge/documents/"+id,{method:"DELETE"}),
 askKnowledge:(query:string,multiHop:boolean)=>request<KnowledgeAnswer>("/api/v1/knowledge/query",{method:"POST",body:JSON.stringify({query,topK:6,multiHop})}),
 listConversations:()=>request<Conversation[]>("/api/v1/memory/conversations"),
 createConversation:(title:string)=>request<Conversation>("/api/v1/memory/conversations",{method:"POST",body:JSON.stringify({title})}),
 conversationMessages:(id:number)=>request<ChatMessage[]>("/api/v1/memory/conversations/"+id+"/messages"),
 sendMemoryMessage:(id:number,content:string)=>request<ChatMessage[]>("/api/v1/memory/conversations/"+id+"/messages",{method:"POST",body:JSON.stringify({content})}),
 deleteConversation:(id:number)=>request<void>("/api/v1/memory/conversations/"+id,{method:"DELETE"}),
 listMemories:()=>request<Memory[]>("/api/v1/memory/memories"),
 createMemory:(content:string,memory_type:Memory["memory_type"],category:string)=>request<Memory>("/api/v1/memory/memories",{method:"POST",body:JSON.stringify({content,memory_type,category,confidence:1})}),
 searchMemories:(query:string)=>request<{memories:Memory[]}>("/api/v1/memory/memories/search",{method:"POST",body:JSON.stringify({query,limit:8})}),
 updateMemory:(id:number,changes:Partial<Pick<Memory,"content"|"memory_type"|"category"|"confidence"|"active">>)=>request<Memory>("/api/v1/memory/memories/"+id,{method:"PATCH",body:JSON.stringify(changes)}),
 deleteMemory:(id:number)=>request<void>("/api/v1/memory/memories/"+id,{method:"DELETE"}),
 listAgentRuns:()=>request<AgentRun[]>("/api/v1/agents/runs"),
 getAgentRun:(id:string)=>request<AgentRun>("/api/v1/agents/runs/"+encodeURIComponent(id)),
 startAgentRun:(goal:string,agents:AgentWorker[])=>request<AgentRun>("/api/v1/agents/runs",{method:"POST",body:JSON.stringify({goal,agents})}),
 approveAgentRun:(id:string,approved:boolean,reason?:string)=>request<AgentRun>("/api/v1/agents/runs/"+encodeURIComponent(id)+"/approval",{method:"POST",body:JSON.stringify({approved,reason})}),
 mcpTools:()=>request<MCPToolSummary[]>("/api/v1/agents/mcp/tools"),
 observabilitySummary:()=>request<{event_count:number;model_call_count:number;http_request_count:number;retrieval_call_count:number;retrieved_chunk_count:number;model_latency_ms:{p50:number;p95:number;average:number};estimated_input_tokens:number;estimated_output_tokens:number;provider_input_tokens:number;provider_output_tokens:number;models:string[];langfuse_configured:boolean;retention:string}>("/api/v1/observability/summary"),
 mlDataset:()=>request<ProductivityDatasetSummary>("/api/v1/ml/dataset"),
 mlMetrics:()=>request<MlMetrics>("/api/v1/ml/metrics"),
 mlPredict:(features:ProductivityFeatures)=>request<ProductivityPrediction>("/api/v1/ml/predict",{method:"POST",body:JSON.stringify(features)}),
 mlExplain:(features:ProductivityFeatures)=>request<ProductivityExplanation>("/api/v1/ml/explain",{method:"POST",body:JSON.stringify(features)}),
 mlClusters:()=>request<ProductivityClusters>("/api/v1/ml/clusters")
};