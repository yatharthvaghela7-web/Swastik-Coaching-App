import {Redirect} from "expo-router";
import {useAuth} from "@/src/auth";
import {ActivityIndicator,View} from "react-native";
export default function Index(){const {user,loading}=useAuth();if(loading)return <View style={{flex:1,alignItems:"center",justifyContent:"center"}}><ActivityIndicator/></View>;return <Redirect href={user?"/dashboard":"/landing"}/>;}
