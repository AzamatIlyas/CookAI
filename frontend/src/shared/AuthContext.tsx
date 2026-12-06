import {createContext,useCallback,useContext,useEffect,useState,type ReactNode} from 'react';
import {getCurrentUser,logoutAccount,type AuthUser} from './api';

type AuthState={user:AuthUser|null;loading:boolean;refresh:()=>Promise<void>;signOut:()=>Promise<void>};
const Context=createContext<AuthState|undefined>(undefined);

export function AuthProvider({children}:{children:ReactNode}){
 const [user,setUser]=useState<AuthUser|null>(null);
 const [loading,setLoading]=useState(true);
 const refresh=useCallback(async()=>{try{setUser(await getCurrentUser())}catch{setUser(null)}finally{setLoading(false)}},[]);
 useEffect(()=>{void refresh()},[refresh]);
 const signOut=useCallback(async()=>{try{await logoutAccount()}finally{setUser(null)}},[]);
 return <Context.Provider value={{user,loading,refresh,signOut}}>{children}</Context.Provider>;
}

export function useAuth(){
 const value=useContext(Context);
 if(!value)throw new Error('useAuth must be used within AuthProvider');
 return value;
}
