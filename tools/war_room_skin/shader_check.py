"""Compiles the six changed shaders of the map without the game, next to the game's own versions.

A shader that does not compile leaves the map black, and a test launch only shows it for the graphics interface of that
computer. This looks at both: Vulkan with glslang, DirectX 11 with Microsoft's compiler.

    python3 shader_check.py --game FOLDER [--fxc fxc.exe] [--work FOLDER] [words]

--game  the game's shader files, as game/gfx/FX, jomini/gfx/FX and clausewitz/gfx/FX below this folder
--fxc   fxc.c of this folder as a Windows program, with d3dcompiler_47.dll beside it; Wine runs it where needed
--work  keeps the unfolded shaders, the listings and what the compilers said
words   only variants whose name contains one of them, for example: pdxborder low

One line per variant: samplers, textures and steps of ours, the game's own in brackets. DirectX allows 16 samplers.
Setup of the compilers: README.md.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MOD = Path(__file__).resolve().parents[2] / "gfx/FX"
SHADERS = ("pdxterrain", "pdxwater", "tree", "mapname", "naval_route", "pdxborder")
QUALITY = {"high": ("HIGH_QUALITY_SHADERS",), "middle": (), "low": ("LOW_QUALITY_SHADERS",)}
# what the engine adds by itself to the defines of an effect, by MainCode
ENGINE = {"PixelShader": ("", "TERRAIN_FLAT_MAP_LERP", "UNDERWATER"), "PixelShaderLowSpec": ("", "TERRAIN_FLAT_MAP_LERP"),
          "GameWaterPixelShader": ("", "JOMINI_REFRACTION_ENABLED"), "PS_leaf": ("", "JOMINI_MAP_OBJECT", "GUI_SHADER")}
STAGES = ("VertexShader", "PixelShader", "ComputeShader", "DomainShader", "HullShader", "GeometryShader")
IGNORED = ("Includes", "Effect", "BlendState", "RasterizerState", "DepthStencilState", "supports_additional_shader_options", "?")
# type of a TextureSampler: the engine's struct, the texture in HLSL
TEXTURES = {"": ("PdxTextureSampler2D", "Texture2D"), "2darray": ("PdxTextureSampler2DArray", "Texture2DArray"),
            "cube": ("PdxTextureSamplerCube", "TextureCube"), "3d": ("PdxTextureSampler3D", "Texture3D"),
            "2dms": ("PdxTextureSampler2DMS", "Texture2DMS<float4>")}
SETTINGS = ("MagFilter", "MinFilter", "MipFilter", "SampleModeU", "SampleModeV", "SampleModeW", "MaxAnisotropy",
            "MipMapLodBias", "Border_Color", "SamplerType", "CompareFunction")


def read(path):
    text = path.read_text(encoding="utf-8-sig", errors="replace").replace("\r", "")
    return re.sub(r"(?m)^(\s*)@(ifdef|ifndef|if|else|elif|endif)\b", r"\1#\2", text)


def items(src):
    """The blocks of an engine file as (kind, name, body). Code [[ ]] stays as it is; outside of it # starts a comment."""
    out, i, n = [], 0, len(src)

    def line_end(i):
        j = src.find("\n", i)
        return n if j < 0 else j

    def block_end(i):
        depth = 0
        while i < n:
            if src.startswith("[[", i):
                i = src.index("]]", i) + 2
            elif src[i] == "#":
                i = line_end(i)
            elif src[i] == '"':
                i = src.index('"', i + 1) + 1
            else:
                depth += {"{": 1, "}": -1}.get(src[i], 0)
                i += 1
                if depth == 0 and src[i - 1] == "}":
                    return i
        raise ValueError("a bracket is missing")

    while True:
        while i < n and (src[i].isspace() or src[i] == "#"):
            i = line_end(i) if src[i] == "#" else i + 1
        if i >= n:
            return out
        code = re.compile(r"Code\s*\[\[").match(src, i)
        if code:
            end = src.index("]]", code.end())
            out.append(("Code", "", src[code.end():end]))
            i = end + 2
            continue
        head = re.compile(r"([A-Za-z_0-9]+)\s*(?:\(\s*([^)]*)\)|([A-Za-z_0-9]+))?\s*=?\s*\{").match(src, i)
        if head:
            end = block_end(head.end() - 1)
            out.append((head[1], (head[2] or head[3] or "").strip(), src[head.end():end - 1]))
            i = end
        else:
            out.append(("?", "", src[i:line_end(i)]))
            i = line_end(i)


def variants():
    """Every effect of our files whose MainCode carries a line of ours, in all settings: name, shader, stage, MainCode, defines."""
    out = {}
    for shader in SHADERS:
        found = items(read(MOD / f"{shader}.shader"))
        ours = {(kind, name) for kind, _, body in found if kind in STAGES for k, name, text in items(body)
                if k == "MainCode" and "cwp" in text.lower()}
        seen = set()
        for kind, effect, body in found:
            if kind != "Effect":
                continue
            defines = re.search(r"Defines\s*=\s*\{([^}]*)\}", body)
            defines = tuple(sorted(re.findall(r'"([^"]+)"', defines[1]))) if defines else ()
            for stage in ("PixelShader", "VertexShader"):
                code = re.search(r'(?m)^\s*%s\s*=\s*"?(\w+)' % stage, body)
                if code and (stage, code[1]) in ours and (stage, code[1], defines) not in seen:
                    seen.add((stage, code[1], defines))
                    for more in ENGINE.get(code[1], ("",)):
                        for quality, flag in QUALITY.items():
                            name = " ".join(filter(None, (shader, effect, "shape" if stage == "VertexShader" else "", more.lower(), quality)))
                            out[name] = shader, stage, code[1], defines + ((more,) if more else ()) + flag
    return out


def members(body):
    out = []
    for line in body.split("\n"):
        if not re.match(r"\s*#\s*(if|ifdef|ifndef|else|elif|endif|define|undef)\b", line):
            line = line.split("//")[0].split("#")[0].rstrip()
            if line.strip() and not re.search(r"[;{}]\s*$", line):
                line += ";"
        out.append(line)
    return "\n".join(out)


def unfold(path, stage, main, defines, folders, share):
    """One MainCode of an engine file as plain HLSL. With share, as for DirectX, textures with the same settings use one
    sampler: there are 16 at most. glslang can't read that form, and Vulkan has no such limit."""
    order, seen, samplers, tops, body, entry = [], set(), {}, [], [], []

    def visit(p):
        if p not in seen:
            seen.add(p)
            found = items(read(p))
            for kind, _, text in found:
                if kind == "Includes":
                    for name in re.findall(r'"([^"]+)"', text):
                        visit(next(f / name for f in [path.parent] + folders if (f / name).exists()))
            order.append((p, found))

    def texture(name, text):
        text = "\n".join(line.split("#")[0] for line in text.split("\n"))
        value = lambda key: re.search(r'(?im)^\s*%s\s*=\s*"?([^"\n]+)"?' % key, text)
        struct, kind = TEXTURES[value("type")[1].strip().lower() if value("type") else ""]
        compare = value("SamplerType") and "compare" in value("SamplerType")[1].lower()
        struct = "PdxTextureSampler2DCmp" if compare else struct
        if not share:
            return f"{struct} {name};\n"
        settings = tuple((k, value(k)[1].strip().lower()) for k in SETTINGS if value(k))
        out = f"{kind} T_{name};\n"
        if settings not in samplers:
            samplers[settings] = f"S_{len(samplers)}"
            out += f"{'SamplerComparisonState' if compare else 'SamplerState'} {samplers[settings]};\n"
        use = "" if struct.endswith("MS") else ", " + samplers[settings]
        return out + f"static const {struct} {name} = {{ T_{name}{use} }};\n"

    def emit(found, p, inside):
        for kind, name, text in found:
            if kind in STAGES and not inside:
                if kind == stage:
                    emit(items(text), p, True)
            elif kind == "Code":
                body.append(text)
            elif kind in ("VertexStruct", "struct"):
                body.append(f"struct {name}\n{{\n{members(text)}\n}};\n")
            elif kind == "ConstantBuffer":
                body.append(f"cbuffer CB_{len(body)}\n{{\n{members(text)}\n}};\n")
            elif kind == "TextureSampler":
                tops.append(texture(name, text))
            elif "BufferTexture" in kind:
                t = re.search(r'(?im)^\s*type\s*=\s*"?(\w+)"?', text)
                t = t[1] if t else "float"
                plain = re.fullmatch(r"(float|int|uint)([234]?)", t)
                body.append(f"RWBuffer<{t}> {name};\n" if "RW" in kind else
                            f"PdxBuffer{t[0].upper()}{t[1:]} {name};\n" if plain else f"StructuredBuffer<{t}> {name};\n")
            elif kind == "MainCode":
                if name == main and (p == path or not entry):
                    entry[:] = [text]
            elif kind not in IGNORED:
                body.append(f"// skipped {kind} {name}\n")

    visit(path)
    for p, found in order:
        emit(found, p, False)
    text = entry[0]
    into, out = re.search(r'Input\s*=\s*"(\w+)"', text), re.search(r'Output\s*=\s*"(\w+)"', text)
    result, meaning = ("float4", " : PDX_COLOR") if out and out[1] == "PDX_COLOR" else (out[1] if out else "void", "")
    code = "".join(b for kind, _, b in items(text) if kind == "Code")
    code = re.sub(r"\bPDX_MAIN\b", f"{result} Main( {f'in {into[1]} Input' if into else ''} ){meaning}", code)
    head = "".join(f"#define {d}\n" for d in ("PDX_HLSL", "PDX_DIRECTX_11") + tuple(defines))
    head += "\n".join(read(next(f / "cw" / n for f in folders if (f / "cw" / n).exists())) for n in ("defines_hlsl.fxh", "defines_common.fxh"))
    # a macro defined twice is a warning for Microsoft's compiler and the end for glslang
    known, lines = set(), []
    for line in (head + "\n" + "".join(tops + body) + code).split("\n"):
        macro = re.match(r"\s*#\s*define\s+(\w+)", line)
        if macro:
            if macro[1] in known:
                lines.append("#undef " + macro[1])
            known.add(macro[1])
        lines.append(line)
    return "\n".join(lines)


class DirectX:
    def __init__(self, program, work):
        self.program, self.env = str(Path(program).resolve()), None
        self.wine = []
        if os.name != "nt":
            wine = shutil.which("wine64") or shutil.which("wine") or "/usr/lib/wine/wine64"
            self.wine = [wine]
            # an empty environment: some variables of the shell stop Wine at once
            self.env = {"HOME": str(Path.home()), "PATH": "/usr/bin:/bin", "WINEDEBUG": "-all", "WINEPREFIX": str(work / "wine"),
                        "WINEDLLOVERRIDES": "d3dcompiler_47=n"}
            (work / "first.hlsl").write_text("float4 Main() : SV_Target { return 0; }\n")
            if not self.run(work / "first.hlsl", "ps_5_0")[0]:  # the first start sets Wine up, before several run at once
                sys.exit("Microsoft's compiler does not start: " + self.run(work / "first.hlsl", "ps_5_0")[1])

    def run(self, hlsl, target):
        listing = hlsl.with_suffix(".asm")
        r = subprocess.run(self.wine + [self.program, str(hlsl), target, str(listing)], env=self.env, capture_output=True, text=True, errors="replace")
        hlsl.with_suffix(".txt").write_text(r.stdout + r.stderr)
        errors = [line for line in (r.stdout + r.stderr).split("\n") if ": error X" in line]
        return r.returncode == 0, errors[0].strip() if errors else (r.stdout + r.stderr).strip()[:200]

    @staticmethod
    def numbers(hlsl):
        text = hlsl.with_suffix(".asm").read_text(errors="replace")
        bound = re.findall(r"(?m)^//\s+\S+\s+(sampler_c|sampler|texture)\s", text)
        return len([b for b in bound if b != "texture"]), bound.count("texture"), int(re.search(r"Approximately (\d+)", text)[1])


def vulkan(hlsl, target):
    spv = hlsl.with_suffix(".spv")
    r = subprocess.run(["glslangValidator", "-D", "-V", "--target-env", "vulkan1.1", "--auto-map-bindings", "--auto-map-locations",
                        "-S", {"ps": "frag", "vs": "vert"}[target[:2]], "-e", "Main", "-o", str(spv), str(hlsl)], capture_output=True, text=True)
    if r.returncode == 0 and shutil.which("spirv-val"):
        r = subprocess.run(["spirv-val", "--target-env", "vulkan1.1", "--relax-block-layout", "--scalar-block-layout", str(spv)], capture_output=True, text=True)
    hlsl.with_suffix(".txt").write_text(r.stdout + r.stderr)
    errors = [line for line in (r.stdout + r.stderr).split("\n") if "rror" in line]
    return r.returncode == 0, errors[0].strip() if errors else ""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--game", required=True, type=Path)
    a.add_argument("--fxc")
    a.add_argument("--work", type=Path)
    a.add_argument("words", nargs="*")
    a = a.parse_args()
    folders = [a.game / part / "gfx/FX" for part in ("game", "jomini", "clausewitz")]
    work = (a.work or Path(tempfile.mkdtemp(prefix="shaders-"))).resolve()
    work.mkdir(parents=True, exist_ok=True)
    directx = DirectX(a.fxc, work) if a.fxc else None
    spirv = shutil.which("glslangValidator")
    if not directx and not spirv:
        sys.exit("no compiler: see README.md")

    every = variants()

    def one(name):
        shader, stage, code, defines = every[name]
        target = {"PixelShader": "ps_5_0", "VertexShader": "vs_5_0"}[stage]
        said, numbers = {}, {}
        for who, folder in (("game", folders[0]), ("ours", MOD)):
            for api, compiler in (("DirectX", directx), ("Vulkan", spirv)):
                if compiler:
                    hlsl = work / f"{name.replace(' ', '-')}.{who}.{api.lower()}.hlsl"
                    hlsl.write_text(unfold(folder / f"{shader}.shader", stage, code, defines, folders, api == "DirectX"))
                    said[api, who] = directx.run(hlsl, target) if api == "DirectX" else vulkan(hlsl, target)
                    if api == "DirectX" and said[api, who][0]:
                        numbers[who] = directx.numbers(hlsl)
        return name, said, numbers

    names = [n for n in every if not a.words or any(w in n for w in a.words)]
    bad = 0
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for name, said, numbers in pool.map(one, names):
            line = f"{name:<58}"
            for api in ("DirectX", "Vulkan"):
                if (api, "ours") in said:
                    line += f" {api} {'ok' if said[api, 'ours'][0] else 'FAILS'}" + ("" if said[api, "game"][0] else " (the game's own fails too)")
            if len(numbers) == 2:
                line += "   " + ", ".join(f"{o} {word} ({g})" for o, g, word in zip(numbers["ours"], numbers["game"], ("samplers", "textures", "steps")))
            print(line)
            for (api, who), (good, error) in said.items():
                if not good and who == "ours":
                    bad += 1
                    print(f"    {api}: {error}")
    print(f"{len(names)} variants, {bad} faults, files in {work}" if a.work else f"{len(names)} variants, {bad} faults")
    if not a.work:
        shutil.rmtree(work, ignore_errors=True)
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
