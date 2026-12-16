#!/usr/bin/env python3
"""Đóng gói 'Cai dat tren Windows.bat' thành 1 file .exe (chạy được trên Windows, build được trên Mac/Linux).
Cần: pip install ziglang.   Chạy: python3 scripts/dong_goi_exe/tao_exe.py
Kết quả: 'Cai dat Ngan hang Toan (Windows).exe' ở thư mục gốc kho."""
import os, subprocess, sys
goc = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
bat = open(os.path.join(goc, "Cai dat tren Windows.bat"), encoding="utf-8").read().replace("\r\n", "\n")
assert 'set "NGUON=%~dp0"' in bat
bat = bat.replace('set "NGUON=%~dp0"', 'set "NGUON=%NH_DIR%"').replace("\n", "\r\n").encode("utf-8")
arr = ",".join(map(str, bat))
c = r'''#include <windows.h>
#include <stdio.h>
static const unsigned char B[] = {%s};
int main(void){
  char exe[MAX_PATH], dir[MAX_PATH], tmp[MAX_PATH], bat[MAX_PATH], cmd[2*MAX_PATH+64];
  SetConsoleOutputCP(65001);
  GetModuleFileNameA(NULL, exe, MAX_PATH);
  strcpy(dir, exe); char *p = strrchr(dir, '\\'); if (p) p[1] = 0;
  SetEnvironmentVariableA("NH_DIR", dir);
  GetTempPathA(MAX_PATH, tmp);
  snprintf(bat, sizeof bat, "%%snh_cai_dat.bat", tmp);
  FILE *f = fopen(bat, "wb"); if (!f) { printf("Khong ghi duoc file tam.\n"); system("pause"); return 1; }
  fwrite(B, 1, sizeof B, f); fclose(f);
  snprintf(cmd, sizeof cmd, "cmd /c \"\"%%s\"\"", bat);
  int rc = system(cmd);
  DeleteFileA(bat);
  return rc;
}
''' % arr
src = os.path.join(goc, "scripts", "dong_goi_exe", "_launcher.c")
open(src, "w").write(c)
out = os.path.join(goc, "Cai dat Ngan hang Toan (Windows).exe")
subprocess.check_call([sys.executable, "-m", "ziglang", "cc", "-target", "x86_64-windows-gnu", "-Os", "-s", src, "-o", out])
os.remove(src)
print("Đã tạo:", out, os.path.getsize(out) // 1024, "KB")
