#pragma once
#include "model.hpp"
#include <windows.h>
#include <windowsx.h>
#include <shellapi.h>
#include <shlobj.h>
#include <shlwapi.h>
#include <wtsapi32.h>
#include <shellscalingapi.h>
#include <gdiplus.h>
#include <cstdio>
#include <cwchar>
#include <string>

namespace miao {
using std::wstring;
constexpr wchar_t ClassName[] = L"MiaoBreak.Desktop.1";
constexpr wchar_t AppName[] = L"望远喵";
constexpr UINT Control = WM_APP + 10, TrayEvent = WM_APP + 11;
enum Command {
    Ping = 1, Show, Settings, History, Preview, Pause, Resume, StartFocus, StopFocus,
    Rest, Quit, Album, Hide, SnoozeNow, LockNow, Save, Minus, Plus, Previous, Next, Back,
    Preset20 = 120, Preset30 = 130, Preset45 = 145, Preset60 = 160
};
inline Tick now() { return GetTickCount64(); }

inline wstring folder(int csidl) {
    wchar_t path[MAX_PATH]{};
    if (FAILED(SHGetFolderPathW(nullptr, csidl | CSIDL_FLAG_CREATE, nullptr, 0, path))) return L"";
    return path;
}
inline wstring selfPath() {
    wchar_t path[32768]{};
    GetModuleFileNameW(nullptr, path, 32768);
    return path;
}

struct Store {
    wstring dir;
    Store() {
        auto root = folder(CSIDL_LOCAL_APPDATA);
        if (!root.empty()) {
            dir = root + L"\\MiaoBreak";
            CreateDirectoryW(dir.c_str(), nullptr);
        }
    }
    wstring file(const wchar_t* name) const { return dir + L"\\" + name; }
    void loadAlbum(KittenBox& box) const {
        if (dir.empty()) return;
        if (auto f = _wfopen(file(L"cats.txt").c_str(), L"rb")) {
            KittenBox saved;
            char extra;
            if (std::fscanf(f, "v1 %u %u %u %u %c", &saved.seen, &saved.remaining,
                            &saved.last, &saved.untilSecret, &extra) == 4 && saved.validSave())
                box = saved;
            std::fclose(f);
        }
    }
    void load(Schedule& schedule, Focus& focus) const {
        if (dir.empty()) return;
        if (auto f = _wfopen(file(L"interval.txt").c_str(), L"rb")) {
            int value = 0;
            char extra;
            if (std::fscanf(f, "%d %c", &value, &extra) == 1 && valid(value)) schedule.minutes = value;
            std::fclose(f);
        }
        if (auto f = _wfopen(file(L"focus.tsv").c_str(), L"rb")) {
            long long start, seconds;
            while (std::fscanf(f, "%lld%lld", &start, &seconds) == 2) {
                if (start > 0 && start < 32503680000LL && seconds > 0 && seconds < 315360000)
                    focus.past.push_back({std::time_t(start), seconds});
            }
            std::fclose(f);
        }
    }
    template<class Write> bool replace(const wchar_t* name, Write write) const {
        if (dir.empty()) return false;
        auto dest = file(name), tmp = dest + L".tmp";
        auto f = _wfopen(tmp.c_str(), L"wb");
        if (!f) return false;
        write(f);
        bool ok = !std::ferror(f);
        ok = std::fclose(f) == 0 && ok;
        if (ok && MoveFileExW(tmp.c_str(), dest.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH))
            return true;
        DeleteFileW(tmp.c_str());
        return false;
    }
    bool settings(int minutes) const {
        return valid(minutes) && replace(L"interval.txt", [&](FILE* f) {
            std::fprintf(f, "%d\n", minutes);
        });
    }
    bool saveAlbum(const KittenBox& box) const {
        return replace(L"cats.txt", [&](FILE* f) {
            std::fprintf(f, "v1 %u %u %u %u\n", box.seen, box.remaining, box.last, box.untilSecret);
        });
    }
    bool save(const Focus& focus, Tick time) const {
        return replace(L"focus.tsv", [&](FILE* f) {
            for (auto& row : focus.past)
                std::fprintf(f, "%lld\t%lld\n", static_cast<long long>(row.start), row.seconds);
            if (focus.elapsed(time))
                std::fprintf(f, "%lld\t%lld\n", static_cast<long long>(focus.start), focus.elapsed(time));
        });
    }
};

inline HWND instance() { return FindWindowW(ClassName, nullptr); }
inline DWORD_PTR send(HWND w, Command cmd) {
    DWORD_PTR result = 0;
    if (!w || !SendMessageTimeoutW(w, Control, cmd, 0, SMTO_ABORTIFHUNG | SMTO_BLOCK, 3500, &result))
        return 0;
    return result;
}

// A shortcut in the current user's Startup folder starts one background instance.
class Install {
    wstring root = folder(CSIDL_LOCAL_APPDATA), menu = folder(CSIDL_PROGRAMS), startup = folder(CSIDL_STARTUP);
    wstring dir = root + L"\\Programs\\MiaoBreak", dest = dir + L"\\MiaoBreak.exe";
    wstring launcher = menu + L"\\望远喵 MiaoBreak.lnk", login = startup + L"\\MiaoBreak.lnk";
    bool validPaths() const { return !root.empty() && !menu.empty() && !startup.empty(); }

    bool link(const wstring& path, const wchar_t* args, bool write) const {
        IShellLinkW* shortcut = nullptr;
        if (FAILED(CoCreateInstance(CLSID_ShellLink, nullptr, CLSCTX_INPROC_SERVER, IID_IShellLinkW,
                                    reinterpret_cast<void**>(&shortcut)))) return false;
        IPersistFile* file = nullptr;
        bool ok = false;
        if (SUCCEEDED(shortcut->QueryInterface(IID_IPersistFile, reinterpret_cast<void**>(&file)))) {
            if (write) {
                ok = SUCCEEDED(shortcut->SetPath(dest.c_str())) && SUCCEEDED(shortcut->SetArguments(args))
                    && SUCCEEDED(shortcut->SetWorkingDirectory(dir.c_str()))
                    && SUCCEEDED(shortcut->SetIconLocation(dest.c_str(), 0))
                    && SUCCEEDED(file->Save(path.c_str(), TRUE));
            } else {
                wchar_t target[MAX_PATH]{}, found[128]{};
                ok = SUCCEEDED(file->Load(path.c_str(), STGM_READ))
                    && SUCCEEDED(shortcut->GetPath(target, MAX_PATH, nullptr, SLGP_RAWPATH))
                    && SUCCEEDED(shortcut->GetArguments(found, 128))
                    && _wcsicmp(target, dest.c_str()) == 0 && wcscmp(found, args) == 0;
            }
            file->Release();
        }
        shortcut->Release();
        return ok;
    }
    bool stop(bool& focused) const {
        HWND old = instance();
        if (!old) return true;
        DWORD id = 0;
        GetWindowThreadProcessId(old, &id);
        HANDLE process = OpenProcess(SYNCHRONIZE, FALSE, id);
        if (!process) return false;
        auto result = send(old, Quit);
        focused = result == 2;
        bool stopped = result && WaitForSingleObject(process, 5000) == WAIT_OBJECT_0;
        CloseHandle(process);
        return stopped;
    }
public:
    bool check() const {
        return validPaths() && PathFileExistsW(dest.c_str())
            && link(launcher, L"--show", false) && link(login, L"--background", false)
            && GetProcAddress(GetModuleHandleW(L"user32.dll"), "LockWorkStation")
            && send(instance(), Ping);
    }
    // Run the downloaded copy, never delete the caller or the user's settings and focus history.
    int run(bool remove) const {
        const auto src = selfPath();
        if (!validPaths() || !_wcsicmp(src.c_str(), dest.c_str())) return 2;
        if ((PathFileExistsW(launcher.c_str()) && !link(launcher, L"--show", false))
            || (PathFileExistsW(login.c_str()) && !link(login, L"--background", false))) return 3;
        if (PathFileExistsW(dest.c_str()) && !PathFileExistsW(launcher.c_str())
            && !PathFileExistsW(login.c_str())) return 3;
        bool focused = false;
        if (remove) {
            if (PathFileExistsW(dest.c_str()) && !stop(focused)) return 4;
            for (auto& path : {login, launcher, dest})
                if (PathFileExistsW(path.c_str()) && !DeleteFileW(path.c_str())) return 5;
            RemoveDirectoryW(dir.c_str());
            return 0;
        }
        SHCreateDirectoryExW(nullptr, dir.c_str(), nullptr);
        wchar_t staged[MAX_PATH]{};
        if (!GetTempFileNameW(dir.c_str(), L"mbr", 0, staged)) return 5;
        if (!CopyFileW(src.c_str(), staged, FALSE) || !stop(focused)
            || !MoveFileExW(staged, dest.c_str(), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH)) {
            DeleteFileW(staged);
            return 5;
        }
        if (!link(launcher, L"--show", true) || !link(login, L"--background", true)) return 6;
        auto args = L"\"" + dest + L"\" " + (focused ? L"--continue-focus" : L"--background");
        PROCESS_INFORMATION process{};
        STARTUPINFOW si{};
        si.cb = sizeof(si);
        if (!CreateProcessW(dest.c_str(), args.data(), nullptr, nullptr, FALSE, 0, nullptr,
                            dir.c_str(), &si, &process)) return 7;
        CloseHandle(process.hThread);
        WaitForInputIdle(process.hProcess, 5000);
        CloseHandle(process.hProcess);
        for (int i=0; i<60 && !instance(); ++i) Sleep(100);
        return check() ? 0 : 8;
    }
};
} // namespace miao
