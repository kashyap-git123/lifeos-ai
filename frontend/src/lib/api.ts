import type {ApiEnvelope,AuthSession,BackendHealth,PageResponse,Task,TaskInterpretation,UserSummary,PlannerPlanRequest,PlannerPlanResponse,KnowledgeDocument,KnowledgeAnswer,Conversation,ChatMessage,Memory} from "@/lib/types";
export class ApiError extends Error{constructor(message:string,public readonly status:number){super(message);this.name="ApiError";}}
async function request<T>(path:string,init?:RequestInit):Promise<T>{let response:Response;try{response=await fetch(path,{...init,credentials:"same-origin",cache:"no-store",headers:init?.body instanceof FormData?{...init?.headers}:{"Content-Type":"application/json",...init?.headers}})}catch{throw new ApiError("The application server could not be reached.",0)}if(response.status===204)return undefined as T;const payload=await response.json().catch(()=>null) as ApiEnvelope<T>|{message?:string;detail?:string}|null;if(!response.ok){const message=payload&&typeof payload==="object"&&"message" in payload&&payload.message?payload.message:payload&&typeof payload==="object"&&"detail" in payload&&payload.detail?payload.detail:"Request failed ("+response.status+").";throw new ApiError(String(message),response.status)}if(payload&&typeof payload==="object"&&"data" in payload)return payload.data as T;if(payload===null)throw new ApiError("The server returned an empty or invalid response.",response.status);return payload as T;}
export type TaskQuery={page?:number;size?:number;status?:string;priority?:string;sortBy?:string;direction?:"ASC"|"DESC"};export type TaskInput={title:string;description?:string|null;priority:string;dueAt?:string|null};
export const api={
 backendHealth:()=>request<BackendHealth>("/api/health/backend"),
 login:(email:string,password:string)=>request<AuthSession>("/api/v1/auth/login",{method:"POST",body:JSON.stringify({email,password})}),
 register:(fullName:string,email:string,password:string)=>request<UserSummary>("/api/v1/auth/register",{method:"POST",body:JSON.stringify({fullName,email,password})}),
 logout:()=>request<{success:boolean}>("/api/v1/auth/logout",{method:"POST"}),
 me:()=>request<UserSummary>("/api/v1/users/me"),
 tasks:(query:TaskQuery={})=>{const params=new URLSearchParams();Object.entries({page:query.page??0,size:query.size??10,sortBy:query.sortBy??"createdAt",direction:query.direction??"DESC",status:query.status,priority:query.priority}).forEach(([k,v])=>{if(v!==undefined&&v!==""&&v!==null)params.set(k,String(v))});return request<PageResponse<Task>>("/api/v1/tasks?"+params.toString())},
 createTask:(task:TaskInput)=>request<Task>("/api/v1/tasks",{method:"POST",body:JSON.stringify(task)}),
 updateTask:(id:number,task:TaskInput&{status:string})=>request<Task>("/api/v1/tasks/"+id,{method:"PUT",body:JSON.stringify(task)}),
 updateTaskStatus:(id:number,status:string)=>request<Task>("/api/v1/tasks/"+id+"/status",{method:"PATCH",body:JSON.stringify({status})}),
 deleteTask:(id:number)=>request<void>("/api/v1/tasks/"+id,{method:"DELETE"}),
 interpretTask:(text:string)=>request<TaskInterpretation>("/api/v1/ai/task-interpretations",{method:"POST",body:JSON.stringify({text})}),
 createPlan:(plan:PlannerPlanRequest)=>request<PlannerPlanResponse>("/api/v1/planner/plan",{method:"POST",body:JSON.stringify(plan)}),
 uploadKnowledgeDocument:(file:File)=>{const data=new FormData();data.append("file",file);return request<{documentId:number;status:string;chunkCount:number;duplicate:boolean}>("/api/v1/knowledge/documents",{method:"POST",body:data})},
 listKnowledgeDocuments:()=>request<{documents:KnowledgeDocument[]}>("/api/v1/knowledge/documents"),
 deleteKnowledgeDocument:(id:number)=>request<{deleted:boolean}>("/api/v1/knowledge/documents/"+id,{method:"DELETE"}),
 askKnowledge:(query:string)=>request<KnowledgeAnswer>("/api/v1/knowledge/answer",{method:"POST",body:JSON.stringify({query,limit:6})}),
 searchKnowledge:(query:string)=>request<{results:Array<{chunkId:number;filename:string;content:string;score:number}>}>("/api/v1/knowledge/search",{method:"POST",body:JSON.stringify({query,limit:6})}),
 createConversation:(title:string)=>request<Conversation>("/api/v1/memory/conversations",{method:"POST",body:JSON.stringify({title})}),
 listConversations:()=>request<{conversations:Conversation[]}>("/api/v1/memory/conversations"),
 getConversation:(id:number)=>request<{conversation:Conversation;messages:ChatMessage[]}>("/api/v1/memory/conversations/"+id),
 deleteConversation:(id:number)=>request<{deleted:boolean}>("/api/v1/memory/conversations/"+id,{method:"DELETE"}),
 sendMessage:(id:number,content:string)=>request<{userMessage:ChatMessage;assistantMessage:ChatMessage;memoriesExtracted:number}>("/api/v1/memory/conversations/"+id+"/messages",{method:"POST",body:JSON.stringify({content})}),
 listMemories:()=>request<{memories:Memory[]}>("/api/v1/memory/memories"),
 deleteMemory:(id:number)=>request<{deleted:boolean}>("/api/v1/memory/memories/"+id,{method:"DELETE"}),
 updateMemory:(id:number,memory:Pick<Memory,"content"|"memoryType"|"category"|"confidence">)=>request<Memory>("/api/v1/memory/memories/"+id,{method:"PUT",body:JSON.stringify(memory)}),
 recallMemories:(query:string)=>request<{memories:Memory[]}>("/api/v1/memory/memories/recall",{method:"POST",body:JSON.stringify({query,limit:8})})
};
