import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from moviepy.video.io.VideoFileClip import VideoFileClip

class MP4ToGIFConverter:
    def __init__(self, root):
        self.root = root
        self.root.title("MP4转GIF转换器")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # --- Variables ---
        self.input_path = tk.StringVar(value="")
        self.output_path = tk.StringVar(value="")
        self.fps_var = tk.IntVar(value=15)
        self.scale_var = tk.DoubleVar(value=0.3)
        self.start_time_var = tk.StringVar(value="")
        self.end_time_var = tk.StringVar(value="")

        self.setup_ui()

    def setup_ui(self):
        # --- Title ---
        title_label = tk.Label(self.root, text="MP4转GIF转换器", font=("Arial", 16, "bold"))
        title_label.pack(pady=(10, 20))

        # --- Input File Selection ---
        input_frame = ttk.LabelFrame(self.root, text="1. 选择输入MP4文件")
        input_frame.pack(fill="x", padx=10, pady=5, ipadx=5, ipady=5)

        ttk.Entry(input_frame, textvariable=self.input_path, state="readonly").pack(fill="x", padx=5, pady=5)
        ttk.Button(input_frame, text="浏览...", command=self.select_input).pack(side="right", padx=5, pady=5)

        # --- Output File Selection ---
        output_frame = ttk.LabelFrame(self.root, text="2. 选择输出GIF位置")
        output_frame.pack(fill="x", padx=10, pady=5, ipadx=5, ipady=5)

        ttk.Entry(output_frame, textvariable=self.output_path, state="readonly").pack(fill="x", padx=5, pady=5)
        ttk.Button(output_frame, text="另存为...", command=self.select_output).pack(side="right", padx=5, pady=5)

        # --- Conversion Settings ---
        settings_frame = ttk.LabelFrame(self.root, text="3. 转换设置")
        settings_frame.pack(fill="x", padx=10, pady=5, ipadx=5, ipady=5)

        # FPS
        fps_frame = ttk.Frame(settings_frame)
        fps_frame.pack(fill="x", padx=5, pady=2)
        ttk.Label(fps_frame, text="帧率 (每秒帧数):").pack(side="left")
        ttk.Scale(fps_frame, from_=1, to=30, variable=self.fps_var, orient="horizontal", length=200, command=self._update_fps_entry).pack(side="left", padx=(10, 0))
        self.fps_entry = ttk.Entry(fps_frame, textvariable=self.fps_var, width=5)
        self.fps_entry.pack(side="left", padx=(5, 0))
        self.fps_entry.bind('<Return>', self._update_fps_from_entry)
        self.fps_entry.bind('<FocusOut>', self._update_fps_from_entry)

        # Scale Factor
        scale_frame = ttk.Frame(settings_frame)
        scale_frame.pack(fill="x", padx=5, pady=2)
        ttk.Label(scale_frame, text="缩放比例 (0.1 - 1.0):").pack(side="left")
        ttk.Scale(scale_frame, from_=0.1, to=1.0, variable=self.scale_var, orient="horizontal", length=200, command=self._update_scale_entry).pack(side="left", padx=(10, 0))
        self.scale_entry = ttk.Entry(scale_frame, textvariable=self.scale_var, width=5)
        self.scale_entry.pack(side="left", padx=(5, 0))
        self.scale_entry.bind('<Return>', self._update_scale_from_entry)
        self.scale_entry.bind('<FocusOut>', self._update_scale_from_entry)

        # Start Time
        start_frame = ttk.Frame(settings_frame)
        start_frame.pack(fill="x", padx=5, pady=2)
        ttk.Label(start_frame, text="开始时间 (秒，可选):").pack(side="left")
        ttk.Entry(start_frame, textvariable=self.start_time_var, width=10).pack(side="left", padx=(10, 0))

        # End Time
        end_frame = ttk.Frame(settings_frame)
        end_frame.pack(fill="x", padx=5, pady=2)
        ttk.Label(end_frame, text="结束时间 (秒，可选):").pack(side="left")
        ttk.Entry(end_frame, textvariable=self.end_time_var, width=10).pack(side="left", padx=(10, 0))


        # --- Convert Button ---
        convert_button = ttk.Button(self.root, text="转换为GIF", command=self.convert)
        convert_button.pack(pady=20)

        # --- Status Bar ---
        self.status_var = tk.StringVar(value="准备就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")

    def select_input(self):
        file_path = filedialog.askopenfilename(
            title="选择MP4文件",
            filetypes=[("MP4文件", "*.mp4"), ("所有文件", "*.*")]
        )
        if file_path:
            self.input_path.set(file_path)
            # Auto-suggest output filename
            base_name = os.path.splitext(os.path.basename(file_path))[0]
            suggested_output = os.path.join(os.path.dirname(file_path), f"{base_name}.gif")
            self.output_path.set(suggested_output)

    def select_output(self):
        file_path = filedialog.asksaveasfilename(
            title="保存GIF文件",
            defaultextension=".gif",
            filetypes=[("GIF文件", "*.gif"), ("所有文件", "*.*")]
        )
        if file_path:
            self.output_path.set(file_path)

    def _update_fps_entry(self, value):
        """Update FPS entry when slider moves"""
        try:
            # Format to integer and round
            fps = round(float(value))
            self.fps_var.set(fps)
            # Update entry text to reflect the rounded value
            self.fps_entry.delete(0, tk.END)
            self.fps_entry.insert(0, str(fps))
        except ValueError:
            pass

    def _update_fps_from_entry(self, event):
        """Update FPS from entry field when user types"""
        try:
            value = self.fps_entry.get()
            fps = float(value)
            # Clamp to valid range
            if fps < 1:
                fps = 1
            elif fps > 30:
                fps = 30
            # Set the variable (this will update the slider)
            self.fps_var.set(fps)
        except ValueError:
            # Reset to default if invalid
            self.fps_var.set(15)

    def _update_scale_entry(self, value):
        """Update scale entry when slider moves"""
        try:
            # Format to 2 decimal places
            scale = round(float(value), 2)
            self.scale_var.set(scale)
            # Update entry text to reflect the rounded value
            self.scale_entry.delete(0, tk.END)
            self.scale_entry.insert(0, str(scale))
        except ValueError:
            pass

    def _update_scale_from_entry(self, event):
        """Update scale from entry field when user types"""
        try:
            value = self.scale_entry.get()
            scale = float(value)
            # Clamp to valid range
            if scale < 0.1:
                scale = 0.1
            elif scale > 1.0:
                scale = 1.0
            # Set the variable (this will update the slider)
            self.scale_var.set(scale)
        except ValueError:
            # Reset to default if invalid
            self.scale_var.set(0.3)

    def convert(self):
        input_file = self.input_path.get()
        output_file = self.output_path.get()
        fps = self.fps_var.get()
        scale = self.scale_var.get()

        if not input_file or not os.path.isfile(input_file):
            messagebox.showerror("错误", "请选择有效的输入MP4文件。")
            return

        if not output_file:
            messagebox.showerror("错误", "请指定输出GIF文件路径。")
            return

        # Validate start/end times if provided
        start_time = None
        end_time = None
        try:
            if self.start_time_var.get():
                start_time = float(self.start_time_var.get())
            if self.end_time_var.get():
                end_time = float(self.end_time_var.get())
            if start_time is not None and end_time is not None and start_time >= end_time:
                raise ValueError("End time must be greater than start time.")
        except ValueError as ve:
            messagebox.showerror("输入错误", f"无效的时间值: {ve}")
            return

        self.status_var.set("正在转换...请稍候。")
        self.root.update_idletasks() # Update UI to show status

        try:
            print(f"Loading video: {input_file}")
            clip = VideoFileClip(input_file)

            # Apply time cropping if specified
            if start_time is not None or end_time is not None:
                # Handle cases where only start or end is provided
                if start_time is None:
                    start_time = 0
                if end_time is None:
                    # Get duration by iterating frames or using other method
                    try:
                        end_time = clip.duration
                    except AttributeError:
                        # Alternative method to get duration
                        end_time = clip.n_frames / clip.fps
                print(f"Cropping from {start_time}s to {end_time}s")
                clip = clip.subclipped(start_time, end_time)

            # Apply scaling
            if scale != 1.0:
                print(f"Resizing with scale factor: {scale}")
                clip = clip.resized(scale)

            # Write the GIF
            print(f"Writing GIF to: {output_file}")
            clip.write_gif(output_file, fps=fps)
            clip.close() # Important to free resources

            original_size_mb = os.path.getsize(input_file) / (1024 * 1024)
            gif_size_mb = os.path.getsize(output_file) / (1024 * 1024)
            
            message = f"转换成功!\n保存到: {output_file}\n\n原始大小: {original_size_mb:.2f} MB\nGIF大小: {gif_size_mb:.2f} MB"
            messagebox.showinfo("成功", message)
            self.status_var.set("转换成功完成!")

        except FileNotFoundError:
            error_msg = f"找不到输入文件: {input_file}"
            messagebox.showerror("文件未找到", error_msg)
            self.status_var.set("错误: 文件未找到。")
            print(error_msg)
        except Exception as e:
            error_msg = f"转换过程中发生错误: {e}"
            messagebox.showerror("转换错误", error_msg)
            self.status_var.set("转换过程中出错。")
            print(error_msg)


if __name__ == "__main__":
    root = tk.Tk()
    app = MP4ToGIFConverter(root)
    root.mainloop()