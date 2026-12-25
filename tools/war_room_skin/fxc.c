/* Compiles one HLSL file with Microsoft's d3dcompiler_47.dll, the compiler of DirectX 11, for shader_check.py.
   fxc.exe in.hlsl target out.asm: writes the listing, prints warnings and errors, ends with 0 if it compiled. */
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <d3dcompiler.h>

typedef HRESULT (WINAPI *compile_fn)(LPCVOID, SIZE_T, LPCSTR, const D3D_SHADER_MACRO *, ID3DInclude *, LPCSTR, LPCSTR, UINT, UINT, ID3DBlob **, ID3DBlob **);
typedef HRESULT (WINAPI *listing_fn)(LPCVOID, SIZE_T, UINT, LPCSTR, ID3DBlob **);

#define SIZE(b) ((b)->lpVtbl->GetBufferSize(b))
#define DATA(b) ((char *)(b)->lpVtbl->GetBufferPointer(b))

int main(int argc, char **argv)
{
	ID3DBlob *code = 0, *said = 0, *listing = 0;
	HMODULE dll = LoadLibraryA("d3dcompiler_47.dll");
	compile_fn compile = dll ? (compile_fn)(void *)GetProcAddress(dll, "D3DCompile") : 0;
	listing_fn list = dll ? (listing_fn)(void *)GetProcAddress(dll, "D3DDisassemble") : 0;
	FILE *f = argc == 4 ? fopen(argv[1], "rb") : 0;
	char *text;
	long n;
	HRESULT r;

	if (!compile || !list || !f) { printf("needs d3dcompiler_47.dll beside it, and: in.hlsl target out.asm\n"); return 2; }
	fseek(f, 0, SEEK_END); n = ftell(f); rewind(f);
	text = malloc(n); n = (long)fread(text, 1, n, f); fclose(f);
	r = compile(text, n, "shader", 0, 0, "Main", argv[2], D3DCOMPILE_ENABLE_BACKWARDS_COMPATIBILITY | D3DCOMPILE_OPTIMIZATION_LEVEL3, 0, &code, &said);
	if (said) printf("%.*s\n", (int)SIZE(said), DATA(said));
	if (FAILED(r) || !code || FAILED(list(DATA(code), SIZE(code), 0, 0, &listing))) return 1;
	f = fopen(argv[3], "wb");
	if (!f) return 2;
	fwrite(DATA(listing), 1, SIZE(listing), f); fclose(f);
	return 0;
}
