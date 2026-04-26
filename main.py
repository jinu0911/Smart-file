import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
import tkinter.scrolledtext as scrolledtext
from datetime import datetime

# 파일 확장자별 분류 규칙
FILE_TYPES = {
    '이미지': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg'],
    '문서': ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.hwp', '.csv'],
    '동영상': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv'],
    '음악': ['.mp3', '.wav', '.aac', '.flac', '.ogg'],
    '압축파일': ['.zip', '.rar', '.7z', '.tar', '.gz', '.alz', '.egg'],
    '설치파일': ['.exe', '.msi', '.apk'],
    '코드': ['.py', '.java', '.c', '.cpp', '.html', '.css', '.js', '.json', '.xml']
}

class SmartFileOrganizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("스마트 파일 정리 도우미")
        self.geometry("500x450")
        self.configure(padx=20, pady=20)
        
        # 폰트 설정
        self.font_title = ("맑은 고딕", 16, "bold")
        self.font_normal = ("맑은 고딕", 10)
        
        self.create_widgets()

    def create_widgets(self):
        # 타이틀
        title_label = tk.Label(self, text="스마트 파일 정리 도우미", font=self.font_title)
        title_label.pack(pady=(0, 5))
        
        desc_label = tk.Label(self, text="지저분한 폴더를 깔끔하게 분류해 드립니다.", font=self.font_normal, fg="gray")
        desc_label.pack(pady=(0, 20))

        # 폴더 선택 프레임
        frame_select = tk.Frame(self)
        frame_select.pack(fill=tk.X, pady=5)
        
        self.lbl_selected_path = tk.Label(frame_select, text="선택된 폴더: 없음", font=self.font_normal, anchor="w", relief="sunken", padx=5)
        self.lbl_selected_path.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3)
        
        btn_select = tk.Button(frame_select, text="폴더 찾기", font=self.font_normal, command=self.select_folder)
        btn_select.pack(side=tk.RIGHT, padx=(10, 0))

        # 정리 시작 버튼
        self.btn_start = tk.Button(self, text="자동 정리 시작!", font=("맑은 고딕", 12, "bold"), bg="#4CAF50", fg="white", command=self.start_organize, state=tk.DISABLED)
        self.btn_start.pack(fill=tk.X, pady=20, ipady=5)

        # 로그 창
        log_label = tk.Label(self, text="진행 상황 로그", font=self.font_normal)
        log_label.pack(anchor="w")
        
        self.txt_log = scrolledtext.ScrolledText(self, height=10, font=("Consolas", 9), state=tk.DISABLED)
        self.txt_log.pack(fill=tk.BOTH, expand=True)
        
        self.selected_folder = ""

    def log(self, message):
        """로그 창에 메시지를 출력합니다."""
        self.txt_log.config(state=tk.NORMAL)
        time_str = datetime.now().strftime("%H:%M:%S")
        self.txt_log.insert(tk.END, f"[{time_str}] {message}\n")
        self.txt_log.see(tk.END)
        self.txt_log.config(state=tk.DISABLED)
        self.update()

    def select_folder(self):
        folder_path = filedialog.askdirectory(title="정리할 폴더를 선택하세요")
        if folder_path:
            self.selected_folder = folder_path
            self.lbl_selected_path.config(text=f"선택된 폴더: {self.selected_folder}")
            self.btn_start.config(state=tk.NORMAL)
            self.log(f"폴더가 선택되었습니다: {self.selected_folder}")

    def get_category(self, ext):
        """확장자에 따른 폴더 이름을 반환합니다."""
        ext = ext.lower()
        for category, extensions in FILE_TYPES.items():
            if ext in extensions:
                return category
        return '기타' # 분류 규칙에 없는 확장자

    def start_organize(self):
        if not self.selected_folder:
            messagebox.showwarning("경고", "먼저 정리할 폴더를 선택해주세요.")
            return

        if not messagebox.askyesno("확인", f"'{self.selected_folder}' 폴더의 정리를 시작하시겠습니까?\n파일들이 하위 폴더로 이동됩니다."):
            return

        self.btn_start.config(state=tk.DISABLED)
        self.log("--- 정리 시작 ---")
        
        try:
            # 지정된 폴더 내의 파일 목록 가져오기
            items = os.listdir(self.selected_folder)
            files = [f for f in items if os.path.isfile(os.path.join(self.selected_folder, f))]
            
            if not files:
                self.log("정리할 파일이 없습니다.")
                messagebox.showinfo("알림", "선택한 폴더에 정리할 파일이 없습니다.")
                self.btn_start.config(state=tk.NORMAL)
                return

            moved_count = 0
            
            for file_name in files:
                file_path = os.path.join(self.selected_folder, file_name)
                
                # 파일 확장자 추출
                _, ext = os.path.splitext(file_name)
                
                if not ext: # 확장자가 없는 파일은 무시하거나 '기타'로 분류
                    category = '기타'
                else:
                    category = self.get_category(ext)
                
                # 목적지 폴더 경로 설정
                target_folder = os.path.join(self.selected_folder, category)
                
                # 목적지 폴더가 없다면 생성
                if not os.path.exists(target_folder):
                    os.makedirs(target_folder)
                    self.log(f"새 폴더 생성: {category}")
                
                # 파일 이동을 위한 최종 목적지 경로
                target_file_path = os.path.join(target_folder, file_name)
                
                # 중복 파일 처리: 이미 같은 이름의 파일이 있으면 이름 변경 (예: 파일(1).txt)
                counter = 1
                while os.path.exists(target_file_path):
                    name_only, extension = os.path.splitext(file_name)
                    new_name = f"{name_only}({counter}){extension}"
                    target_file_path = os.path.join(target_folder, new_name)
                    counter += 1
                
                try:
                    shutil.move(file_path, target_file_path)
                    self.log(f"이동: {file_name} -> [{category}] 폴더")
                    moved_count += 1
                except Exception as e:
                    self.log(f"오류 ({file_name}): {e}")

            self.log(f"--- 정리 완료! (총 {moved_count}개 파일 이동) ---")
            messagebox.showinfo("완료", f"파일 정리가 완료되었습니다!\n총 {moved_count}개의 파일이 분류되었습니다.")
            
        except Exception as e:
            self.log(f"심각한 오류 발생: {e}")
            messagebox.showerror("오류", f"정리 중 오류가 발생했습니다.\n{e}")
        finally:
            self.btn_start.config(state=tk.NORMAL)


if __name__ == "__main__":
    app = SmartFileOrganizerApp()
    app.mainloop()
