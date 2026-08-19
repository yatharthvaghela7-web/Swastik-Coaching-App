import React,{useState} from "react";
import {View,Text,TextInput,Pressable,StyleSheet,ActivityIndicator,ScrollView,useWindowDimensions} from "react-native";
import {useRouter} from "expo-router";
import {theme} from "@/src/theme";
import {useAuth} from "@/src/auth";

const roles=[
 {key:"student",label:"Student",email:"arjun@swastik.edu",password:"student123"},
 {key:"parent",label:"Parent",email:"parent@swastik.edu",password:"parent123"},
 {key:"teacher",label:"Teacher",email:"priya@swastik.edu",password:"teacher123"},
 {key:"admin",label:"Admin",email:"admin@swastik.edu",password:"admin123"}
];
export default function Login(){
 const r=useRouter();const {login}=useAuth();const {width}=useWindowDimensions();const [role,setRole]=useState("student");
 const [email,setEmail]=useState("");const [password,setPassword]=useState("");const [err,setErr]=useState("");const [busy,setBusy]=useState(false);
 const demo=roles.find(x=>x.key===role)!;
 const submit=async()=>{if(!email||!password){setErr("Enter email and password");return}setBusy(true);setErr("");try{await login(email.trim(),password);r.replace("/dashboard")}catch(e:any){setErr(e.message)}finally{setBusy(false)}};
 const wide=width>=900;
 return <ScrollView contentContainerStyle={s.scroll}><View style={[s.inner,wide&&s.innerWide]}><Pressable onPress={()=>r.back()}><Text style={s.back}>‹ Back</Text></Pressable>
 <Text style={s.title}>Welcome back</Text><Text style={s.sub}>Choose your role</Text>
 <View style={s.grid}>{roles.map(x=><Pressable key={x.key} onPress={()=>{setRole(x.key);setEmail(x.email);setPassword(x.password)}} style={[s.role,role===x.key&&s.sel]}><Text style={[s.roleText,role===x.key&&{color:"#fff"}]}>{x.label}</Text></Pressable>)}</View>
 <TextInput style={s.input} placeholder="Email" autoCapitalize="none" value={email} onChangeText={setEmail}/>
 <TextInput style={s.input} placeholder="Password" secureTextEntry value={password} onChangeText={setPassword}/>
 {err?<Text style={s.err}>{err}</Text>:null}
 <Pressable style={s.btn} onPress={submit} disabled={busy}>{busy?<ActivityIndicator color="#fff"/>:<Text style={s.btnText}>Sign In</Text>}</Pressable>
 <Pressable onPress={()=>{setEmail(demo.email);setPassword(demo.password)}}><Text style={s.demo}>Fill demo {demo.label}</Text></Pressable>
 </View></ScrollView>
}
const s=StyleSheet.create({scroll:{flexGrow:1,backgroundColor:theme.colors.surface,padding:24,paddingTop:60},inner:{width:"100%",maxWidth:560,alignSelf:"center"},innerWide:{maxWidth:620},back:{color:theme.colors.brand,fontWeight:"700"},title:{fontSize:30,fontWeight:"800",marginTop:35,color:theme.colors.text},sub:{color:theme.colors.muted,marginVertical:15},grid:{flexDirection:"row",flexWrap:"wrap",gap:10,marginBottom:20},role:{width:"48%",padding:14,borderWidth:1,borderColor:theme.colors.border,borderRadius:12,backgroundColor:"#fff"},sel:{backgroundColor:theme.colors.brand,borderColor:theme.colors.brand},roleText:{fontWeight:"700",textAlign:"center"},input:{backgroundColor:"#fff",borderWidth:1,borderColor:theme.colors.border,borderRadius:12,padding:15,marginBottom:12},btn:{backgroundColor:theme.colors.brand,padding:16,borderRadius:12,alignItems:"center",marginTop:5},btnText:{color:"#fff",fontWeight:"800"},err:{color:theme.colors.error,marginBottom:10},demo:{color:theme.colors.brand,textAlign:"center",marginTop:18,fontWeight:"700"}});
