import {View,Text,Pressable,StyleSheet,useWindowDimensions} from "react-native";
import {useRouter} from "expo-router";
import {theme} from "@/src/theme";
export default function Landing(){const r=useRouter();const {width}=useWindowDimensions();const wide=width>=900;return <View style={s.c}><View style={[s.inner,wide&&s.innerWide]}>
<View style={s.logo}><Text style={s.logoText}>SE</Text></View>
<Text style={s.title}>SWASTIK EDUCATION</Text><Text style={s.sub}>Learn • Grow • Achieve</Text>
<Text style={s.desc}>Swastik Education | Contact: +91 93761 07188 | Jodhpur Village, Ahmedabad, Gujarat 380015</Text>,
<Pressable style={s.btn} onPress={()=>r.push("/login")}><Text style={s.btnText}>Sign In</Text></Pressable>
</View></View>}
const s=StyleSheet.create({c:{flex:1,backgroundColor:theme.colors.surface,alignItems:"center",justifyContent:"center",padding:28},inner:{width:"100%",maxWidth:520,alignItems:"center"},innerWide:{maxWidth:620},logo:{width:92,height:92,borderRadius:46,backgroundColor:theme.colors.brandSoft,alignItems:"center",justifyContent:"center"},logoText:{fontSize:34,fontWeight:"800",color:theme.colors.brand},title:{fontSize:25,fontWeight:"800",marginTop:18,color:theme.colors.text},sub:{color:theme.colors.muted,marginTop:6},desc:{textAlign:"center",color:theme.colors.muted,lineHeight:22,marginVertical:34},btn:{backgroundColor:theme.colors.brand,width:"100%",padding:16,borderRadius:14,alignItems:"center"},btnText:{color:"#fff",fontWeight:"800",fontSize:16}});
