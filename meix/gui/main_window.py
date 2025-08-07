import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox
from core.ssh_client import SSHClient
from core.file_manager import FileManager
import threading

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("meix - SSH Terminal & File Transfer")
        self.geometry("900x600")
        self.resizable(False, False)
        self.ssh = None
        self.sftp = None

        self.create_widgets()

    def create_widgets(self):
        conn_frame = ttk.LabelFrame(self, text="SSH Connection")
        conn_frame.pack(fill='x', padx=10, pady=5)
        ttk.Label(conn_frame, text="Host:").grid(row=0, column=0)
        self.entry_host = ttk.Entry(conn_frame, width=16)
        self.entry_host.grid(row=0, column=1, padx=2)
        ttk.Label(conn_frame, text="Port:").grid(row=0, column=2)
        self.entry_port = ttk.Entry(conn_frame, width=6)
        self.entry_port.insert(0, "22")
        self.entry_port.grid(row=0, column=3, padx=2)
        ttk.Label(conn_frame, text="Username:").grid(row=0, column=4)
        self.entry_user = ttk.Entry(conn_frame, width=14)
        self.entry_user.grid(row=0, column=5, padx=2)
        ttk.Label(conn_frame, text="Password:").grid(row=0, column=6)
        self.entry_pass = ttk.Entry(conn_frame, width=14, show="*")
        self.entry_pass.grid(row=0, column=7, padx=2)
        self.btn_connect = ttk.Button(conn_frame, text="Connect", command=self.connect_ssh)
        self.btn_connect.grid(row=0, column=8, padx=5)
        self.btn_disconnect = ttk.Button(conn_frame, text="Disconnect", command=self.disconnect_ssh, state='disabled')
        self.btn_disconnect.grid(row=0, column=9, padx=5)

        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        terminal_frame = ttk.LabelFrame(paned, text="Terminal")
        paned.add(terminal_frame, weight=2)
        terminal_frame.pack_propagate(False)
        self.text_terminal = scrolledtext.ScrolledText(terminal_frame, height=28, width=60, font=("Consolas", 11))
        self.text_terminal.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.entry_command = ttk.Entry(terminal_frame)
        self.entry_command.pack(fill=tk.X, padx=5, pady=2)
        self.entry_command.bind("<Return>", self.send_command)
        self.btn_send_cmd = ttk.Button(terminal_frame, text="Send", command=self.send_command)
        self.btn_send_cmd.pack(padx=5, pady=2)
        file_frame = ttk.LabelFrame(paned, text="File Transfer")
        paned.add(file_frame, weight=1)
        file_frame.pack_propagate(False)
        ttk.Label(file_frame, text="Remote Directory:").pack(pady=2)
        self.entry_remotepath = ttk.Entry(file_frame, width=35)
        self.entry_remotepath.pack(pady=2)
        self.entry_remotepath.insert(0, ".")
        self.btn_list = ttk.Button(file_frame, text="List Files", command=self.list_remote_files)
        self.btn_list.pack(pady=2)
        self.listbox_files = tk.Listbox(file_frame, width=40, height=20)
        self.listbox_files.pack(padx=5, pady=5)
        file_btn_frame = ttk.Frame(file_frame)
        file_btn_frame.pack(pady=2)
        self.btn_download = ttk.Button(file_btn_frame, text="Download", command=self.download_file)
        self.btn_download.pack(side=tk.LEFT, padx=5)
        self.btn_upload = ttk.Button(file_btn_frame, text="Upload", command=self.upload_file)
        self.btn_upload.pack(side=tk.LEFT, padx=5)

    def connect_ssh(self):
        host = self.entry_host.get()
        port = int(self.entry_port.get())
        user = self.entry_user.get()
        passwd = self.entry_pass.get()
        try:
            self.ssh = SSHClient(host, port, user, passwd)
            self.ssh.connect()
            self.sftp = self.ssh.open_sftp()
            self.text_terminal.insert(tk.END, "[+] Connected to {}\n".format(host))
            self.btn_connect['state'] = 'disabled'
            self.btn_disconnect['state'] = 'normal'
        except Exception as e:
            messagebox.showerror("Connection Error", str(e))

    def disconnect_ssh(self):
        try:
            if self.sftp: self.sftp.close()
            if self.ssh: self.ssh.close()
            self.text_terminal.insert(tk.END, "[*] Disconnected\n")
        except:
            pass
        self.btn_connect['state'] = 'normal'
        self.btn_disconnect['state'] = 'disabled'

    def send_command(self, event=None):
        cmd = self.entry_command.get()
        if not cmd or not self.ssh:
            return
        self.text_terminal.insert(tk.END, "> {}\n".format(cmd))
        self.text_terminal.see(tk.END)
        self.entry_command.delete(0, tk.END)
        thread = threading.Thread(target=self.run_command, args=(cmd,))
        thread.daemon = True
        thread.start()

    def run_command(self, cmd):
        try:
            out, err = self.ssh.exec_command(cmd)
            result = out + err
            self.text_terminal.insert(tk.END, result)
            self.text_terminal.see(tk.END)
        except Exception as e:
            self.text_terminal.insert(tk.END, "Command failed: {}\n".format(e))

    def list_remote_files(self):
        dir_path = self.entry_remotepath.get()
        if not self.sftp: return
        def list_files():
            try:
                files = self.sftp.listdir(dir_path)
                self.listbox_files.delete(0, tk.END)
                for f in files:
                    self.listbox_files.insert(tk.END, f)
            except Exception as e:
                messagebox.showerror("Remote List Error", str(e))
        threading.Thread(target=list_files, daemon=True).start()

    def download_file(self):
        dir_path = self.entry_remotepath.get()
        selection = self.listbox_files.curselection()
        if not selection or not self.sftp: return
        filename = self.listbox_files.get(selection[0])
        local_path = filedialog.asksaveasfilename(initialfile=filename)
        if not local_path: return
        def download():
            try:
                self.sftp.get(f"{dir_path}/{filename}", local_path)
                messagebox.showinfo("Download", f"Downloaded to: {local_path}")
            except Exception as e:
                messagebox.showerror("Download Error", str(e))
        threading.Thread(target=download, daemon=True).start()

    def upload_file(self):
        dir_path = self.entry_remotepath.get()
        local_path = filedialog.askopenfilename()
        if not local_path or not self.sftp: return
        remote_filename = local_path.split("/")[-1]
        def upload():
            try:
                self.sftp.put(local_path, f"{dir_path}/{remote_filename}")
                messagebox.showinfo("Upload", f"Uploaded: {remote_filename}")
                self.list_remote_files()
            except Exception as e:
                messagebox.showerror("Upload Error", str(e))
        threading.Thread(target=upload, daemon=True).start()

    def run(self):
        self.mainloop()
