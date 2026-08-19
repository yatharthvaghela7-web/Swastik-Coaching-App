import React,{createContext,useContext,useEffect,useState} from "react";
import AsyncStorage from "@react-native-async-storage/async-storage";
import {api} from "./api";

type User = any;
const C=createContext<any>(null);
export function AuthProvider({children}:any){
  const [user,setUser]=useState<User>(null); const [loading,setLoading]=useState(true);
  useEffect(()=>{(async()=>{try{const t=await AsyncStorage.getItem("swastik_token");if(t){const u=await api.me();setUser(u)}}catch{}finally{setLoading(false)}})()},[]);
  const login=async(email:string,password:string)=>{const d=await api.login(email,password);await AsyncStorage.setItem("swastik_token",d.access_token);setUser(d.user);return d.user};
  const logout=async()=>{await AsyncStorage.removeItem("swastik_token");setUser(null)};
  return <C.Provider value={{user,loading,login,logout}}>{children}</C.Provider>
}
export const useAuth=()=>useContext(C);
