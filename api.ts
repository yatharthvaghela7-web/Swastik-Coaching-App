import {Platform} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";

// Override in deployment with EXPO_PUBLIC_API_URL, e.g. https://api.example.com/api
// Local defaults work for Expo Web, iOS simulator and Android emulator.
const envUrl = (process.env.EXPO_PUBLIC_API_URL || "").trim();
const localUrl = Platform.OS === "android" ? "http://10.0.2.2:8000/api" : "http://localhost:8000/api";
export const API_URL = envUrl || localUrl;

async function request(path:string, options:any={}) {
  const token = await AsyncStorage.getItem("swastik_token");
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: { "Content-Type":"application/json", ...(token ? {Authorization:`Bearer ${token}`} : {}), ...(options.headers||{}) }
  });
  const data = await res.json().catch(()=>({}));
  if(!res.ok) throw new Error(data.detail || "Request failed");
  return data;
}
const post=(path:string,body:any)=>request(path,{method:"POST",body:JSON.stringify(body)});
const patch=(path:string,body:any)=>request(path,{method:"PATCH",body:JSON.stringify(body)});
export const api = {
  login:(email:string,password:string)=>post("/auth/login",{email,password}),
  me:()=>request("/auth/me"), dashboard:()=>request("/dashboard"),
  students:(params:string="")=>request(`/students${params}`),
  createStudent:(body:any)=>post("/students",body),
  deleteStudent:(id:string)=>request(`/students/${id}`,{method:"DELETE"}),
  teachers:()=>request("/teachers"), createTeacher:(body:any)=>post("/teachers",body),
  attendance:(sid:string)=>request(`/attendance/student/${sid}`),
  saveAttendance:(body:any)=>post("/attendance/bulk",body),
  fees:()=>request("/fees/me"), feeSummary:()=>request("/fees/summary"),
  timetable:()=>request("/timetable"), createTimetable:(body:any)=>post("/timetable",body),
  tests:()=>request("/tests"), createTest:(body:any)=>post("/tests",body),
  results:(sid:string)=>request(`/results/${sid}`), saveResult:(body:any)=>post("/results",body),
  homework:()=>request("/homework"), createHomework:(body:any)=>post("/homework",body),
  materials:()=>request("/materials"), createMaterial:(body:any)=>post("/materials",body),
  notices:()=>request("/notices"), createNotice:(body:any)=>post("/notices",body),
  enquiries:()=>request("/enquiries"), createEnquiry:(body:any)=>post("/enquiries",body), updateEnquiry:(id:string,status:string)=>patch(`/enquiries/${id}`,{status}),
};
