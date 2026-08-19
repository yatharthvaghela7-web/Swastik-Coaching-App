import React,{useEffect,useState} from "react";
import {View,Text,ScrollView,Pressable,StyleSheet,ActivityIndicator,useWindowDimensions} from "react-native";
import {useRouter} from "expo-router";
import {useAuth} from "@/src/auth";
import {api} from "@/src/api";
import {theme} from "@/src/theme";

type Item=[string,string,string];
const learning:Item[]=[["Attendance","attendance","✓"],["Fees","fees","₹"],["Timetable","timetable","▦"],["Tests & Results","tests","★"],["Homework","homework","□"],["Study Materials","materials","◫"],["Notices","notices","!"]];
const admin:Item[]=[["Students","students","♟"],["Teachers","teachers","♜"],["Admission Enquiries","enquiries","?"],["Attendance","attendance","✓"],["Tests & Results","tests","★"],["Homework","homework","□"],["Study Materials","materials","◫"],["Timetable","timetable","▦"],["Notices","notices","!"]];
const teacher:Item[]=[["Students","students","♟"],["Mark Attendance","attendance","✓"],["Tests & Results","tests","★"],["Homework","homework","□"],["Study Materials","materials","◫"],["Timetable","timetable","▦"],["Notices","notices","!"]];
export default function Dashboard(){
 const {user,logout}=useAuth(); const r=useRouter(); const {width}=useWindowDimensions(); const [d,setD]=useState<any>(null); const [loading,setLoading]=useState(true);
 useEffect(()=>{api.dashboard().then(setD).catch(()=>{}).finally(()=>setLoading(false))},[]);
 if(loading)return <View style={s.center}><ActivityIndicator color={theme.colors.brand}/></View>;
 const items=user?.role==="admin"?admin:user?.role==="teacher"?teacher:learning;
 const title=user?.role==="admin"?"Control Center":user?.role==="teacher"?"Teaching Workspace":"My Learning Space";
 const wide=width>=900;
 return <ScrollView style={s.c} contentContainerStyle={s.scroll}><View style={[s.content,wide&&s.contentWide]}>
  <View style={s.top}><View><Text style={s.muted}>Welcome back</Text><Text style={s.name}>{user?.name}</Text><Text style={s.badge}>{user?.role?.toUpperCase()}</Text></View><Pressable onPress={logout}><Text style={s.logout}>Logout</Text></Pressable></View>
  <View style={s.hero}><Text style={s.heroTitle}>{title}</Text><Text style={s.heroSub}>{user?.role==="admin"?"Manage your coaching center from one place.":user?.role==="teacher"?"Manage classes, attendance and academic work.":"Track attendance, classes and academic progress."}</Text></View>
  <View style={s.stats}>
   {user?.role==="admin"?<><Stat title="Students" value={d?.students??0}/><Stat title="Teachers" value={d?.teachers??0}/><Stat title="New Enquiries" value={d?.enquiries??0}/></>:<><Stat title="Attendance" value={`${d?.attendance??0}%`}/><Stat title="Homework" value={d?.homework??0}/><Stat title="Tests" value={d?.tests??0}/></>}
  </View>
  <Text style={s.section}>Quick Access</Text><View style={s.grid}>{items.map(([label,key,icon])=><Pressable key={`${key}-${label}`} style={s.card} onPress={()=>r.push(`/feature?type=${key}` as any)}><Text style={s.icon}>{icon}</Text><Text style={s.cardText}>{label}</Text></Pressable>)}</View>
 </View></ScrollView>
}
function Stat({title,value}:any){return <View style={s.stat}><Text style={s.muted}>{title}</Text><Text style={s.statValue}>{value}</Text></View>}
const s=StyleSheet.create({c:{flex:1,backgroundColor:theme.colors.surface},center:{flex:1,alignItems:"center",justifyContent:"center"},top:{flexDirection:"row",justifyContent:"space-between",alignItems:"flex-start"},muted:{color:theme.colors.muted},name:{fontSize:24,fontWeight:"800",color:theme.colors.text,marginTop:3},badge:{fontSize:10,color:theme.colors.brand,fontWeight:"800",marginTop:4},logout:{color:theme.colors.brand,fontWeight:"800"},hero:{backgroundColor:theme.colors.brand,borderRadius:20,padding:22,marginVertical:22},heroTitle:{color:"#fff",fontSize:22,fontWeight:"800"},heroSub:{color:"#fff",opacity:.9,marginTop:6,lineHeight:20},stats:{flexDirection:"row",gap:10},stat:{backgroundColor:"#fff",borderRadius:14,padding:16,flex:1,borderWidth:1,borderColor:theme.colors.border},statValue:{fontSize:20,fontWeight:"800",marginTop:8,color:theme.colors.text},section:{fontSize:18,fontWeight:"800",marginVertical:18,color:theme.colors.text},grid:{flexDirection:"row",flexWrap:"wrap",gap:12},card:{backgroundColor:"#fff",width:"47%",minWidth:150,padding:18,borderRadius:16,borderWidth:1,borderColor:theme.colors.border},scroll:{padding:20},content:{width:"100%",alignSelf:"center"},contentWide:{maxWidth:1100},icon:{fontSize:24,color:theme.colors.brand,fontWeight:"800"},cardText:{fontWeight:"700",marginTop:10,color:theme.colors.text}});
