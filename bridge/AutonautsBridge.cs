using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Text;
using UnityEngine;

/// <summary>
/// In-game bridge assembly. Every method writes its output into a raw buffer
/// owned by the host process, so no managed object ever crosses the boundary
/// and the GC can never invalidate a pointer we hold.
/// </summary>
public static class ABridge
{
    static readonly BindingFlags F = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance;
    static readonly BindingFlags SF = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static;

    sealed class Sink
    {
        unsafe byte* _p;
        int _cap, _len;
        public unsafe Sink(long addr, int cap) { _p = (byte*)addr; _cap = cap; _len = 0; }
        public int Length { get { return _len; } }
        public unsafe void W(string s)
        {
            if (s == null) { W("null"); return; }
            for (int i = 0; i < s.Length; i++)
            {
                if (_len >= _cap) return;
                _p[_len++] = (byte)s[i];
            }
        }
        public void W(int v) { W(v.ToString()); }
        public void W(long v) { W(v.ToString()); }
        public void W(float v) { W(v.ToString("0.###")); }
        public void W(double v) { W(v.ToString("0.###")); }
        public void NL() { W("\n"); }
        public void Sep() { W("|"); }
    }

    // ---- type discovery ---------------------------------------------------
    static Type FindType(string name)
    {
        Type t = Type.GetType(name);
        if (t != null) return t;
        Assembly[] asms = AppDomain.CurrentDomain.GetAssemblies();
        for (int i = 0; i < asms.Length; i++)
        {
            try
            {
                t = asms[i].GetType(name, false);
                if (t != null) return t;
            }
            catch { }
        }
        return null;
    }

    static string Fmt(object o, int depth)
    {
        if (o == null) return "null";
        Type t = o.GetType();
        if (t.IsPrimitive || t.IsEnum || o is string) return o.ToString();
        if (o is UnityEngine.Object)
        {
            UnityEngine.Object u = (UnityEngine.Object)o;
            if (u == null) return "null";
            return "<" + u.GetType().Name + "#" + u.GetInstanceID() + ">";
        }
        if (depth > 0)
        {
            FieldInfo[] fs = t.GetFields(F);
            StringBuilder sb = new StringBuilder("{");
            for (int i = 0; i < fs.Length; i++)
            {
                if (i > 0) sb.Append(";");
                sb.Append(fs[i].Name).Append("=");
                object v = null;
                try { v = fs[i].GetValue(o); } catch { }
                sb.Append(Fmt(v, depth - 1));
            }
            return sb.Append("}").ToString();
        }
        return "<" + t.Name + ">";
    }

    // ---- object enumeration ----------------------------------------------
    public static unsafe int DumpObjects(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        UnityEngine.Object[] objs;
        try { objs = UnityEngine.Object.FindObjectsOfType(typeof(BaseClass)); }
        catch (Exception e) { k.W("ERR "); k.W(e.Message); k.NL(); return -1; }

        for (int i = 0; i < objs.Length; i++)
        {
            BaseClass b = objs[i] as BaseClass;
            if (b == null) continue;
            k.W(b.GetType().Name); k.Sep();
            try { k.W((int)b.m_TypeIdentifier); } catch { k.W("?"); }
            k.Sep();
            try { k.W((int)b.m_UniqueID); } catch { k.W("?"); }
            k.Sep();
            try
            {
                Vector3 p = ((Component)b).transform.position;
                k.W(p.x); k.W(","); k.W(p.y); k.W(","); k.W(p.z);
            }
            catch { k.W("-"); }
            k.Sep();
            try
            {
                TileCoordObject t = b as TileCoordObject;
                if (t != null)
                {
                    object tc = typeof(TileCoordObject).GetField("m_TileCoord", F).GetValue(t);
                    k.W(Fmt(tc, 1));
                }
                else k.W("-");
            }
            catch (Exception e) { k.W("tc:"); k.W(e.GetType().Name); }
            k.Sep();
            k.W(b.m_ModelName);
            k.NL();
        }
        return objs.Length;
    }

    /// <summary>Same as DumpObjects but with the camera projection applied.</summary>
    public static unsafe int DumpScreen(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        Camera cam = null;
        Camera[] cams = Camera.allCameras;
        for (int i = 0; i < cams.Length; i++)
            if (cam == null || cams[i].depth > cam.depth) cam = cams[i];

        k.W("CAM|");
        if (cam != null)
        {
            k.W("" + cam.name); k.Sep();
            Vector3 cp = cam.transform.position;
            k.W(cp.x); k.W(","); k.W(cp.y); k.W(","); k.W(cp.z); k.Sep();
            k.W("ortho=" + cam.orthographic + " size=" + cam.orthographicSize);
        }
        else k.W("none");
        k.NL();

        int n = 0;
        UnityEngine.Object[] objs;
        try { objs = UnityEngine.Object.FindObjectsOfType(typeof(BaseClass)); }
        catch (Exception e) { k.W("ERR "); k.W(e.Message); k.NL(); return -1; }

        for (int i = 0; i < objs.Length; i++)
        {
            BaseClass b = objs[i] as BaseClass;
            if (b == null) continue;
            Vector3 wp;
            try { wp = ((Component)b).transform.position; } catch { continue; }
            int sx = 0, sy = 0;
            if (cam != null)
            {
                Vector3 sp = cam.WorldToScreenPoint(wp);
                sx = (int)sp.x;
                sy = Screen.height - (int)sp.y;
            }
            k.W(b.GetType().Name); k.Sep();
            try { k.W((int)b.m_UniqueID); } catch { k.W("?"); }
            k.Sep(); k.W(sx); k.Sep(); k.W(sy); k.Sep();
            k.W(wp.x); k.W(","); k.W(wp.z); k.Sep();
            try { k.W((int)b.m_TypeIdentifier); } catch { k.W("?"); }
            k.NL();
            n++;
        }
        return n;
    }

    /// <summary>Dump every instance of a named type with all fields.</summary>
    public static unsafe int DumpInstances(long addr, int cap, long pName)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        Type t = FindTypeDeep(typeName);
        if (t == null) { k.W("NOTYPE "); k.W(typeName); k.NL(); return -1; }
        UnityEngine.Object[] objs;
        try { objs = UnityEngine.Object.FindObjectsOfType(t); }
        catch (Exception e) { k.W("ERR "); k.W(e.Message); k.NL(); return -1; }
        k.W("COUNT "); k.W(objs.Length); k.NL();
        for (int i = 0; i < objs.Length && i < 40; i++)
        {
            object o = objs[i];
            if (o == null) continue;
            k.W(t.Name); k.Sep(); k.W(i); k.Sep();
            k.W(Fmt(o, 2));
            k.NL();
        }
        return objs.Length;
    }

    /// <summary>Dump static fields of a named type.</summary>
    public static unsafe int DumpStatics(long addr, int cap, long pName)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        Type t = FindTypeDeep(typeName);
        if (t == null) { k.W("NOTYPE "); k.W(typeName); k.NL(); return -1; }
        FieldInfo[] fs = t.GetFields(SF);
        for (int i = 0; i < fs.Length; i++)
        {
            k.W(fs[i].FieldType.Name); k.Sep(); k.W(fs[i].Name); k.Sep();
            object v = null;
            try { v = fs[i].GetValue(null); } catch (Exception e) { k.W("!" + e.GetType().Name); continue; }
            k.W(Fmt(v, 1));
            k.NL();
        }
        return fs.Length;
    }

    /// <summary>Find loaded type names containing a substring.</summary>
    public static unsafe int ListTypes(long addr, int cap, long pName)
    {
        Sink k = new Sink(addr, cap);
        string filter = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        if (filter == null) filter = "";
        int n = 0;
        Assembly[] asms = AppDomain.CurrentDomain.GetAssemblies();
        for (int i = 0; i < asms.Length; i++)
        {
            Type[] ts;
            try { ts = asms[i].GetTypes(); } catch { continue; }
            for (int j = 0; j < ts.Length; j++)
            {
                string nm = ts[j].Name;
                if (filter.Length > 0 && nm.IndexOf(filter, StringComparison.OrdinalIgnoreCase) < 0) continue;
                k.W(nm); k.Sep(); k.W(ts[j].Namespace); k.Sep(); k.W(asms[i].GetName().Name); k.NL();
                n++;
            }
        }
        return n;
    }

    static Camera GameCam()
    {
        // Pick the camera that actually renders the player: the world view follows
        // the farmer, so a stale/renamed camera would project him off-screen.
        Camera[] cams = Camera.allCameras;
        Vector3 pp;
        if (PlayerPos(out pp))
        {
            for (int i = 0; i < cams.Length; i++)
            {
                Camera c = cams[i];
                if (c == null || !c.isActiveAndEnabled) continue;
                Vector3 sp = c.WorldToScreenPoint(pp);
                if (sp.z > 0f && sp.x >= 0f && sp.x < Screen.width && sp.y >= 0f && sp.y < Screen.height)
                    return c;
            }
        }
        for (int i = 0; i < cams.Length; i++) if (cams[i].name == "SecondCamera") return cams[i];
        Camera best = null;
        for (int i = 0; i < cams.Length; i++) if (best == null || cams[i].depth > best.depth) best = cams[i];
        return best;
    }

    public static unsafe int Project(long addr, int cap, float wx, float wz)
    {
        Sink k = new Sink(addr, cap);
        Camera cam = GameCam();
        if (cam == null) { k.W("ERR nocam"); return -1; }
        Vector3 sp = cam.WorldToScreenPoint(new Vector3(wx, 0f, wz));
        k.W(sp.x); k.Sep(); k.W(Screen.height - sp.y); k.Sep(); k.W(sp.z);
        return 0;
    }

    public static unsafe int Echo(long addr, int cap, string s)
    {
        Sink k = new Sink(addr, cap);
        k.W("LEN "); k.W(s == null ? -1 : s.Length); k.Sep();
        k.W(s == null ? "NULL" : s); k.Sep();
        k.W("CAP "); k.W(cap);
        return 0;
    }

    public static unsafe int EchoP(long addr, int cap, long p)
    {
        Sink k = new Sink(addr, cap);
        string s = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(p));
        k.W("LEN "); k.W(s == null ? -1 : s.Length); k.Sep(); k.W(s == null ? "NULL" : s);
        return 0;
    }

    public static unsafe int QueryP(long addr, int cap, long pName, float wx, float wz, float radius)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        k.W("NAME "); k.W(typeName); k.NL();
        Type t = FindTypeDeep(typeName);
        if (t == null) { k.W("NOTYPE "); k.W(typeName); return -1; }
        UnityEngine.Object[] objs;
        try { objs = UnityEngine.Object.FindObjectsOfType(t); }
        catch (Exception e) { k.W("ERR "); k.W(e.Message); return -1; }
        Camera cam = GameCam();
        float r2 = radius * radius;
        int n = 0;
        for (int i = 0; i < objs.Length; i++)
        {
            if (objs[i] == null) continue;
            Vector3 wp;
            try { wp = ((Component)objs[i]).transform.position; } catch { continue; }
            float dx = wp.x - wx, dz = wp.z - wz;
            if (dx * dx + dz * dz > r2) continue;
            BaseClass b = objs[i] as BaseClass;
            k.W(t.Name); k.Sep();
            try { k.W(b == null ? 0 : b.m_UniqueID); } catch { k.W(0); }
            k.Sep();
            k.W(wp.x); k.W(","); k.W(wp.z); k.Sep();
            if (cam != null)
            {
                Vector3 sp = cam.WorldToScreenPoint(wp);
                k.W(sp.x); k.W(","); k.W(Screen.height - sp.y);
            }
            k.NL();
            n++;
        }
        k.W("N "); k.W(n);
        return n;
    }

    static readonly System.Collections.Generic.Dictionary<string, Type> _tcache = new System.Collections.Generic.Dictionary<string, Type>();

    static Type FindTypeDeep(string name)
    {
        Type hit;
        if (_tcache.TryGetValue(name, out hit)) return hit;
        Assembly[] asms = AppDomain.CurrentDomain.GetAssemblies();
        for (int i = 0; i < asms.Length; i++)
        {
            Type[] ts;
            try { ts = asms[i].GetTypes(); }
            catch (ReflectionTypeLoadException rle) { ts = rle.Types; }
            catch { continue; }
            for (int j = 0; j < ts.Length; j++) if (ts[j] != null && ts[j].Name == name) { _tcache[name] = ts[j]; return ts[j]; }
        }
        return null;
    }

    public static unsafe int Query(long addr, int cap, string typeName, float wx, float wz, float radius)
    {
        Sink k = new Sink(addr, cap);
        Type t = FindTypeDeep(typeName);
        if (t == null) { k.W("NOTYPE "); k.W(typeName); return -1; }
        UnityEngine.Object[] objs;
        try { objs = UnityEngine.Object.FindObjectsOfType(t); }
        catch (Exception e) { k.W("ERR "); k.W(e.Message); return -1; }
        Camera cam = GameCam();
        float r2 = radius * radius;
        int n = 0;
        for (int i = 0; i < objs.Length; i++)
        {
            if (objs[i] == null) continue;
            Vector3 wp;
            try { wp = ((Component)objs[i]).transform.position; } catch { continue; }
            float dx = wp.x - wx, dz = wp.z - wz;
            if (dx * dx + dz * dz > r2) continue;
            BaseClass b = objs[i] as BaseClass;
            k.W(t.Name); k.Sep();
            try { k.W(b == null ? 0 : b.m_UniqueID); } catch { k.W(0); }
            k.Sep();
            k.W(wp.x); k.W(","); k.W(wp.z); k.Sep();
            if (cam != null)
            {
                Vector3 sp = cam.WorldToScreenPoint(wp);
                k.W(sp.x); k.W(","); k.W(Screen.height - sp.y);
            }
            k.NL();
            n++;
        }
        k.W("N "); k.W(n);
        return n;
    }

    /// <summary>Field names+values of the first instance of a type.</summary>
    public static unsafe int Fields(long addr, int cap, long pName)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        UnityEngine.Object[] objs = FindAll(typeName);
        if (objs == null) { k.W("NOTYPE "); k.W(typeName); return -1; }
        if (objs.Length == 0 || objs[0] == null) { k.W("NOOBJ "); k.W(typeName); return -1; }
        object o = objs[0];
        Type t = o.GetType();
        FieldInfo[] fs = t.GetFields(F);
        for (int i = 0; i < fs.Length; i++)
        {
            k.W(fs[i].FieldType.Name); k.Sep(); k.W(fs[i].Name); k.Sep();
            object v = null;
            try { v = fs[i].GetValue(o); } catch (Exception e) { k.W("!" + e.GetType().Name); continue; }
            k.W(Render(v, 1));
            k.NL();
        }
        // walk up the hierarchy so inherited fields show up too
        Type b = t.BaseType;
        int guard = 0;
        while (b != null && b != typeof(MonoBehaviour) && guard++ < 8)
        {
            FieldInfo[] bf = b.GetFields(F | BindingFlags.DeclaredOnly);
            for (int i = 0; i < bf.Length; i++)
            {
                k.W("^" + bf[i].FieldType.Name); k.Sep(); k.W(bf[i].Name); k.Sep();
                object v = null;
                try { v = bf[i].GetValue(o); } catch (Exception e) { k.W("!" + e.GetType().Name); continue; }
                k.W(Render(v, 1));
                k.NL();
            }
            b = b.BaseType;
        }
        return fs.Length;
    }

    static string Render(object v, int depth)
    {
        if (v == null) return "null";
        Type t = v.GetType();
        if (t.IsPrimitive || t.IsEnum || v is string) return v.ToString();
        if (v is UnityEngine.Object)
        {
            UnityEngine.Object u = (UnityEngine.Object)v;
            if (u == null) return "null";
            return "<" + u.GetType().Name + "#" + u.GetInstanceID() + ">";
        }
        ICollection c = v as ICollection;
        if (c != null)
        {
            StringBuilder s = new StringBuilder("[n=" + c.Count);
            int i = 0;
            foreach (object e in c) { if (i++ >= 8) { s.Append(",..."); break; } s.Append(",").Append(Render(e, 0)); }
            return s.Append("]").ToString();
        }
        if (depth > 0)
        {
            FieldInfo[] fs = t.GetFields(F);
            StringBuilder sb = new StringBuilder("{");
            for (int i = 0; i < fs.Length; i++)
            {
                if (i > 0) sb.Append(";");
                sb.Append(fs[i].Name).Append("=");
                object x = null;
                try { x = fs[i].GetValue(v); } catch { }
                sb.Append(Render(x, depth - 1));
            }
            return sb.Append("}").ToString();
        }
        return "<" + t.Name + ">";
    }

    static object GF(Type t, string name, object o)
    {
        for (Type c = t; c != null && c != typeof(MonoBehaviour); c = c.BaseType)
        {
            FieldInfo f = c.GetField(name, F);
            if (f != null) { try { return f.GetValue(o); } catch { return null; } }
        }
        return null;
    }

    static float AsFloat(object o) { try { return o == null ? 0f : Convert.ToSingle(o); } catch { return 0f; } }
    static int AsInt(object o) { try { return o == null ? 0 : Convert.ToInt32(o); } catch { return 0; } }
    static string EnumText(object o) { if (o == null) return "-"; try { return o.ToString(); } catch { return "?"; } }
    static bool Alive(object o)
    {
        if (o == null) return false;
        UnityEngine.Object u = o as UnityEngine.Object;
        return u == null || u != null;
    }

    /// <summary>One-call snapshot: position, energy, state, hands, backpack.</summary>
    public static unsafe int State(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        UnityEngine.Object[] pl = FindAll("FarmerPlayer");
        if (pl == null || pl.Length == 0 || pl[0] == null) { k.W("NOPLAYER"); return -1; }
        object f = pl[0];
        Type ft = f.GetType();
        Vector3 wp = ((Component)pl[0]).transform.position;
        Camera cam = GameCam();
        Vector3 sp = cam != null ? cam.WorldToScreenPoint(wp) : Vector3.zero;

        k.W("P"); k.Sep(); k.W(wp.x); k.Sep(); k.W(wp.z); k.Sep(); k.W(sp.x); k.Sep();
        k.W(cam != null ? Screen.height - sp.y : -1f); k.NL();
        k.W("E"); k.Sep(); k.W(AsFloat(GF(ft, "m_Energy", f))); k.NL();
        k.W("S"); k.Sep(); k.W(EnumText(GF(ft, "m_State", f))); k.NL();

        object carry = GF(ft, "m_FarmerCarry", f);
        if (carry != null)
        {
            Type ct = carry.GetType();
            IList cl = GF(ct, "m_CarryObject", carry) as IList;
            k.W("C"); k.Sep(); k.W(AsInt(GF(ct, "m_CarrySlotsUsed", carry)));
            k.Sep(); k.W(AsInt(GF(ct, "m_TotalCapacity", carry))); k.Sep();
            if (cl != null)
                for (int i = 0; i < cl.Count; i++)
                {
                    object e = cl[i];
                    if (!Alive(e)) continue;
                    k.W(EnumText(GF(e.GetType(), "m_TypeIdentifier", e))); k.W("+");
                }
            k.NL();
        }

        object inv = GF(ft, "m_FarmerInventory", f);
        if (inv != null)
        {
            Type it = inv.GetType();
            IList il = GF(it, "m_Objects", inv) as IList;
            k.W("I"); k.Sep(); k.W(AsInt(GF(it, "m_TotalCapacity", inv))); k.Sep();
            if (il != null)
                for (int i = 0; i < il.Count; i++)
                {
                    object e = il[i];
                    if (!Alive(e)) continue;
                    k.W(EnumText(GF(e.GetType(), "m_TypeIdentifier", e))); k.W("+");
                }
            k.NL();
        }
        return 0;
    }

    // ---- new in v9 -------------------------------------------------------

    static UnityEngine.Object[] FindAll(string name)
    {
        Type t = FindTypeDeep(name);
        if (t == null) return null;
        try { return UnityEngine.Object.FindObjectsOfType(t); } catch { return null; }
    }

    static bool PlayerPos(out Vector3 pp)
    {
        pp = Vector3.zero;
        UnityEngine.Object[] pl = FindAll("FarmerPlayer");
        if (pl == null) return false;
        for (int i = 0; i < pl.Length; i++)
        {
            if (pl[i] == null) continue;
            try { pp = ((Component)pl[i]).transform.position; return true; } catch { }
        }
        return false;
    }

    /// <summary>Every FarmerPlayer: wx|wz|sx|sy per line (all of them).</summary>
    public static unsafe int Player(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        UnityEngine.Object[] objs = FindAll("FarmerPlayer");
        if (objs == null) { k.W("NOTYPE FarmerPlayer"); return -1; }
        Camera cam = GameCam();
        int n = 0;
        for (int i = 0; i < objs.Length; i++)
        {
            if (objs[i] == null) continue;
            Vector3 wp;
            try { wp = ((Component)objs[i]).transform.position; } catch { continue; }
            Vector3 sp = cam != null ? cam.WorldToScreenPoint(wp) : Vector3.zero;
            k.W(wp.x); k.Sep(); k.W(wp.z); k.Sep(); k.W(sp.x); k.Sep();
            k.W(cam != null ? Screen.height - sp.y : -1f);
            k.NL();
            n++;
        }
        k.W("N "); k.W(n);
        return n;
    }

    /// <summary>
    /// Nearest instances of a type around the player. First line "P wx|wz",
    /// then Type|uid|wx,wz|sx,sy|dist per hit, then "N count".
    /// </summary>
    public static unsafe int NearP(long addr, int cap, long pName, float radius)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        Vector3 pp;
        if (!PlayerPos(out pp)) { k.W("NOPLAYER"); return -1; }
        k.W("P "); k.W(pp.x); k.Sep(); k.W(pp.z); k.NL();
        UnityEngine.Object[] objs = FindAll(typeName);
        if (objs == null) { k.W("NOTYPE "); k.W(typeName); return -1; }
        Camera cam = GameCam();
        float r2 = radius * radius;
        int n = 0;
        for (int i = 0; i < objs.Length; i++)
        {
            if (objs[i] == null) continue;
            Vector3 wp;
            try { wp = ((Component)objs[i]).transform.position; } catch { continue; }
            float dx = wp.x - pp.x, dz = wp.z - pp.z;
            float d2 = dx * dx + dz * dz;
            if (d2 > r2) continue;
            BaseClass b = objs[i] as BaseClass;
            Vector3 sp = cam != null ? cam.WorldToScreenPoint(wp) : Vector3.zero;
            k.W(typeName); k.Sep();
            try { k.W(b == null ? 0 : b.m_UniqueID); } catch { k.W(0); }
            k.Sep(); k.W(wp.x); k.W(","); k.W(wp.z); k.Sep();
            k.W(sp.x); k.W(","); k.W(cam != null ? Screen.height - sp.y : -1f); k.Sep();
            k.W((float)Math.Sqrt(d2));
            k.NL();
            n++;
        }
        k.W("N "); k.W(n);
        return n;
    }

    /// <summary>Plain instance count of a named type.</summary>
    public static unsafe int CountP(long addr, int cap, long pName)
    {
        Sink k = new Sink(addr, cap);
        string typeName = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pName));
        UnityEngine.Object[] objs = FindAll(typeName);
        if (objs == null) { k.W("NOTYPE "); k.W(typeName); return -1; }
        int n = 0;
        for (int i = 0; i < objs.Length; i++) if (objs[i] != null) n++;
        k.W(n);
        return n;
    }

    /// <summary>Snap the camera back onto the player, same as the game's own recentre control.</summary>
    public static unsafe int Recentre(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        System.Reflection.BindingFlags f =
            System.Reflection.BindingFlags.Instance |
            System.Reflection.BindingFlags.Public |
            System.Reflection.BindingFlags.NonPublic;
        foreach (System.Reflection.Assembly asm in AppDomain.CurrentDomain.GetAssemblies())
        {
            Type[] ts;
            try { ts = asm.GetTypes(); }
            catch (System.Reflection.ReflectionTypeLoadException rle) { ts = rle.Types; }
            catch { continue; }
            foreach (Type t in ts)
            {
                if (t == null || !typeof(MonoBehaviour).IsAssignableFrom(t)) continue;
                System.Reflection.MethodInfo mi;
                try { mi = t.GetMethod("RecentreCamera", f); } catch { continue; }
                if (mi == null) continue;
                UnityEngine.Object[] objs = FindAll(t.Name);
                if (objs == null || objs.Length == 0) continue;
                for (int i = 0; i < objs.Length; i++)
                {
                    if (objs[i] == null) continue;
                    try
                    {
                        mi.Invoke(objs[i], null);
                        k.W("OK "); k.W(t.Name); k.W("#"); k.W(i);
                        return 1;
                    }
                    catch (Exception e) { k.W("ERR "); k.W(e.GetType().Name); }
                }
            }
        }
        k.W("NONE");
        return 0;
    }

    public static unsafe int Methods(long addr, int cap, long pType)
    {
        Sink k = new Sink(addr, cap);
        Type t = FindTypeDeep(System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pType)));
        if (t == null) { k.W("NOTYPE"); k.NL(); return 0; }
        string tn = t.Name;
        int n = 0;
        while (t != null && t != typeof(object))
        {
            MethodInfo[] ms = t.GetMethods(BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.DeclaredOnly);
            for (int i = 0; i < ms.Length; i++)
            {
                MethodInfo mi = ms[i];
                if (mi.Name.StartsWith("get_") || mi.Name.StartsWith("set_")) continue;
                k.W(mi.Name); k.Sep();
                ParameterInfo[] ps = mi.GetParameters();
                for (int j = 0; j < ps.Length; j++) { if (j > 0) k.W(","); k.W(ps[j].ParameterType.Name); }
                k.Sep(); k.W(mi.IsStatic ? "S" : "I"); k.W(" "); k.W(tn); k.NL();
                n++;
            }
            t = t.BaseType;
        }
        return n;
    }

    public static unsafe int CallOne(long addr, int cap, long pType, long pMethod)
    {
        Sink k = new Sink(addr, cap);
        Type t = FindTypeDeep(System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pType)));
        if (t == null) { k.W("NOTYPE"); k.NL(); return 0; }
        string mn = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(new IntPtr(pMethod));
        MethodInfo mi = t.GetMethod(mn, BindingFlags.Instance | BindingFlags.Static | BindingFlags.Public | BindingFlags.NonPublic);
        if (mi == null) { k.W("NOMETHOD "); k.W(mn); k.NL(); return 0; }
        if (mi.GetParameters().Length != 0) { k.W("PARAMS "); k.W(mi.GetParameters().Length); k.NL(); return 0; }
        object[] objs = FindAll(t.Name);
        int ok = 0;
        for (int i = 0; i < objs.Length; i++)
        {
            if (objs[i] == null) continue;
            try
            {
                object r = mi.Invoke(objs[i], null);
                k.W("OK#"); k.W(i);
                if (r != null) { k.W(" ->"); k.W(Render(r, 0)); }
                k.NL();
                ok++;
            }
            catch (Exception e)
            {
                Exception ie = e.InnerException ?? e;
                k.W("ERR#"); k.W(i); k.W(" "); k.W(ie.GetType().Name); k.W(" "); k.W(ie.Message); k.NL();
            }
        }
        return ok;
    }

    public static unsafe int FollowPlayer(long addr, int cap)
    {
        Sink k = new Sink(addr, cap);
        object[] cms = FindAll("CameraManager");
        object[] fars = FindAll("FarmerPlayer");
        if (cms.Length == 0) { k.W("NOCAM"); k.NL(); return 0; }
        if (fars.Length == 0) { k.W("NOPLAYER"); k.NL(); return 0; }
        object root = GF(fars[0].GetType(), "m_ModelRoot", fars[0]);
        if (root == null) { k.W("NOROOT"); k.NL(); return 0; }
        Type t = cms[0].GetType();
        MethodInfo mi = null;
        MethodInfo[] ms = t.GetMethods(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
        for (int i = 0; i < ms.Length; i++)
        {
            if (ms[i].Name != "TrackObject") continue;
            ParameterInfo[] ps = ms[i].GetParameters();
            if (ps.Length == 1) { mi = ms[i]; break; }
        }
        if (mi == null) { k.W("NOMETHOD"); k.NL(); return 0; }
        try
        {
            mi.Invoke(cms[0], new object[] { root });
            k.W("OK root="); k.W(Render(root, 0));
        }
        catch (Exception e)
        {
            Exception ie = e.InnerException ?? e;
            k.W("ERR "); k.W(ie.GetType().Name); k.W(" "); k.W(ie.Message);
        }
        k.NL();
        return 0;
    }
}
