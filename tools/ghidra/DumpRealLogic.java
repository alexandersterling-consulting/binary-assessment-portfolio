// DumpRealLogic.java - Ghidra 12.2 headless post-script for the portfolio deep-dive.
// Writes one JSON file containing:
//   - program identity (name, executable path, SHA-256, image base, Ghidra version)
//   - function count
//   - decompiled C for the three MSVC initializer functions (FUN_140001000, FUN_1400010c0, FUN_140001180)
//   - one selected function with a loop, a branch and a pointer/struct dereference,
//     with its disassembly bytes, decompiled C, callers and callees
//@category Portfolio
//@author Alexander Sterling

import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.app.decompiler.DecompiledFunction;
import ghidra.framework.Application;
import ghidra.program.model.address.Address;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.InstructionIterator;
import ghidra.program.model.listing.Listing;
import java.io.File;
import java.io.FileInputStream;
import java.io.PrintWriter;
import java.security.MessageDigest;
import java.util.*;

public class DumpRealLogic extends GhidraScript {

    private static String esc(String s) {
        if (s == null) return "";
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            switch (c) {
                case '"': sb.append("\\\""); break;
                case '\\': sb.append("\\\\"); break;
                case '\n': sb.append("\\n"); break;
                case '\r': sb.append("\\r"); break;
                case '\t': sb.append("\\t"); break;
                default:
                    if (c < 0x20 || c > 0x7e) sb.append(String.format("\\u%04x", (int) c));
                    else sb.append(c);
            }
        }
        return sb.toString();
    }

    private static String hex(byte[] b) {
        StringBuilder sb = new StringBuilder();
        for (byte x : b) sb.append(String.format("%02x", x & 0xff));
        return sb.toString();
    }

    private String fileSha256(String path) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            File f = new File(path);
            if (!f.isFile()) return "";
            FileInputStream in = new FileInputStream(f);
            byte[] buf = new byte[65536];
            int n;
            while ((n = in.read(buf)) > 0) md.update(buf, 0, n);
            in.close();
            return hex(md.digest());
        } catch (Exception e) {
            return "";
        }
    }

    private String disasm(Function f) {
        StringBuilder sb = new StringBuilder();
        Listing listing = currentProgram.getListing();
        InstructionIterator it = listing.getInstructions(f.getBody(), true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            byte[] bytes;
            try {
                bytes = ins.getBytes();
            } catch (Exception e) {
                bytes = new byte[0];
            }
            sb.append(ins.getAddress()).append("  ")
              .append(hex(bytes)).append("  ")
              .append(ins.toString()).append("\n");
        }
        return sb.toString();
    }

    private String decompile(DecompInterface di, Function f) {
        try {
            DecompileResults res = di.decompileFunction(f, 120, monitor);
            if (res == null || !res.decompileCompleted()) return null;
            DecompiledFunction df = res.getDecompiledFunction();
            return df == null ? null : df.getC();
        } catch (Exception e) {
            return null;
        }
    }

    private boolean[] features(Function f) {
        boolean loop = false, branch = false, deref = false;
        InstructionIterator it = currentProgram.getListing().getInstructions(f.getBody(), true);
        while (it.hasNext()) {
            Instruction ins = it.next();
            String mn = ins.getMnemonicString().toLowerCase();
            String text = ins.toString().toLowerCase();
            if (mn.startsWith("j") && !mn.equals("jmp")) branch = true;
            if (mn.startsWith("j")) {
                Address[] flows = ins.getFlows();
                if (flows != null) {
                    for (Address a : flows) {
                        if (a != null && a.compareTo(ins.getAddress()) < 0) loop = true;
                    }
                }
            }
            if (text.contains("[") || text.contains("ptr_")) deref = true;
        }
        return new boolean[] { loop, branch, deref };
    }

    private int instrCount(Function f) {
        int n = 0;
        InstructionIterator it = currentProgram.getListing().getInstructions(f.getBody(), true);
        while (it.hasNext()) { it.next(); n++; }
        return n;
    }

    private String listJson(java.util.Collection<String> items) {
        StringBuilder sb = new StringBuilder("[");
        boolean first = true;
        for (String s : items) {
            if (!first) sb.append(",");
            first = false;
            sb.append("\"").append(esc(s)).append("\"");
        }
        sb.append("]");
        return sb.toString();
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String outPath = args.length > 0 ? args[0] : "real-logic-raw.json";

        String exePath = currentProgram.getExecutablePath();
        String sha = fileSha256(exePath);
        String gver = Application.getApplicationVersion();
        Listing listing = currentProgram.getListing();
        ghidra.program.model.listing.FunctionManager fm = currentProgram.getFunctionManager();

        DecompInterface di = new DecompInterface();
        di.openProgram(currentProgram);

        // three initializer functions
        String[] initNames = { "FUN_140001000", "FUN_1400010c0", "FUN_140001180" };
        List<String> initJson = new ArrayList<>();
        for (String nm : initNames) {
            for (Function f : fm.getFunctions(true)) {
                if (f.getName().equals(nm)) {
                    String c = decompile(di, f);
                    if (c != null) {
                        initJson.add("{\"name\":\"" + esc(nm) + "\",\"entry\":\"" + f.getEntryPoint() +
                            "\",\"decompiled_c\":\"" + esc(c) + "\"}");
                    }
                    break;
                }
            }
        }

        // pick a function with loop + branch + pointer dereference
        String chosenName = null, chosenEntry = null, chosenC = null, chosenDis = null;
        int chosenCount = 0;
        List<String> chosenCallers = new ArrayList<>();
        List<String> chosenCallees = new ArrayList<>();

        List<Function> candidates = new ArrayList<>();
        FunctionIterator fit = fm.getFunctions(true);
        while (fit.hasNext()) {
            Function f = fit.next();
            if (f.isThunk() || f.isExternal()) continue;
            int n = instrCount(f);
            if (n < 30 || n > 400) continue;
            candidates.add(f);
        }
        Collections.sort(candidates, new Comparator<Function>() {
            public int compare(Function a, Function b) { return Integer.compare(instrCount(a), instrCount(b)); }
        });

        int tried = 0;
        for (Function f : candidates) {
            if (++tried > 150) break;
            boolean[] ft = features(f);
            if (!(ft[0] && ft[1] && ft[2])) continue;
            String c = decompile(di, f);
            if (c == null) continue;
            boolean cLoop = c.contains("while (") || c.contains("for (") || c.contains("do {");
            boolean cBranch = c.contains("if (") || c.contains("switch (");
            boolean cDeref = c.contains("->") || c.contains("*(");
            if (cLoop && cBranch && cDeref) {
                chosenName = f.getName();
                chosenEntry = f.getEntryPoint().toString();
                chosenC = c;
                chosenDis = disasm(f);
                chosenCount = instrCount(f);
                for (Function cf : f.getCallingFunctions(monitor)) chosenCallers.add(cf.getName());
                for (Function cf : f.getCalledFunctions(monitor)) chosenCallees.add(cf.getName());
                break;
            }
        }

        di.dispose();

        StringBuilder sb = new StringBuilder();
        sb.append("{\n");
        sb.append("  \"ghidra_version\": \"").append(esc(gver)).append("\",\n");
        sb.append("  \"program_name\": \"").append(esc(currentProgram.getName())).append("\",\n");
        sb.append("  \"executable_path\": \"").append(esc(exePath)).append("\",\n");
        sb.append("  \"sha256\": \"").append(esc(sha)).append("\",\n");
        sb.append("  \"image_base\": \"").append(currentProgram.getImageBase()).append("\",\n");
        sb.append("  \"function_count\": ").append(fm.getFunctionCount()).append(",\n");
        sb.append("  \"initializers\": [").append(String.join(",", initJson)).append("],\n");
        sb.append("  \"real_logic\": {");
        if (chosenName != null) {
            sb.append("\"name\":\"").append(esc(chosenName)).append("\",");
            sb.append("\"entry\":\"").append(esc(chosenEntry)).append("\",");
            sb.append("\"instruction_count\":").append(chosenCount).append(",");
            sb.append("\"callers\":").append(listJson(chosenCallers)).append(",");
            sb.append("\"callees\":").append(listJson(chosenCallees)).append(",");
            sb.append("\"disassembly\":\"").append(esc(chosenDis)).append("\",");
            sb.append("\"decompiled_c\":\"").append(esc(chosenC)).append("\"");
        }
        sb.append("}\n");
        sb.append("}\n");

        PrintWriter pw = new PrintWriter(new File(outPath));
        pw.print(sb.toString());
        pw.close();
        println("WROTE " + outPath + " chosen=" + chosenName + " functionCount=" + fm.getFunctionCount());
    }
}
