#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from decimal import Decimal, InvalidOperation, getcontext
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

getcontext().prec = 28  # plenty for file naming increments

APP_TITLE = "Series Renamer"

class SeriesRenamerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('820x560')
        self.minsize(760, 520)
        try:
            self.iconbitmap(False, default='')
        except Exception:
            pass

        self.files = []  # list of Path

        # ---- Controls ----
        self.series_mode = tk.StringVar(value='int')
        self.start_value = tk.StringVar(value='1')
        self.include_original = tk.BooleanVar(value=True)
        self.position = tk.StringVar(value='prefix')
        self.separator = tk.StringVar(value=' ')
        self.pad_integers = tk.BooleanVar(value=True)
        self.on_conflict = tk.StringVar(value='counter')  # 'counter' or 'skip'

        self._build_ui()

    # -- UI --
    def _build_ui(self):
        # Top: Series settings
        top = ttk.LabelFrame(self, text='Series Settings')
        top.pack(fill='x', padx=10, pady=8)

        rb_frame = ttk.Frame(top)
        rb_frame.pack(side='left', padx=10, pady=8)
        ttk.Label(rb_frame, text='Series type:').grid(row=0, column=0, sticky='w')
        ttk.Radiobutton(rb_frame, text='Integer (1, 2, 3, …)', variable=self.series_mode, value='int', command=self._on_mode_change).grid(row=1, column=0, sticky='w')
        ttk.Radiobutton(rb_frame, text='Decimal (1.1, 1.2, 1.3, …)', variable=self.series_mode, value='dec', command=self._on_mode_change).grid(row=2, column=0, sticky='w')

        start_frame = ttk.Frame(top)
        start_frame.pack(side='left', padx=20, pady=8)
        ttk.Label(start_frame, text='Start from:').grid(row=0, column=0, sticky='w')
        self.start_entry = ttk.Entry(start_frame, textvariable=self.start_value, width=12)
        self.start_entry.grid(row=1, column=0, sticky='w')

        place_frame = ttk.Frame(top)
        place_frame.pack(side='left', padx=20, pady=8)
        ttk.Label(place_frame, text='Place series:').grid(row=0, column=0, sticky='w')
        ttk.Radiobutton(place_frame, text='Prefix', variable=self.position, value='prefix').grid(row=1, column=0, sticky='w')
        ttk.Radiobutton(place_frame, text='Suffix', variable=self.position, value='suffix').grid(row=2, column=0, sticky='w')

        opts_frame = ttk.Frame(top)
        opts_frame.pack(side='left', padx=20, pady=8)
        ttk.Checkbutton(opts_frame, text='Include original filename', variable=self.include_original).grid(row=0, column=0, sticky='w')
        ttk.Label(opts_frame, text='Separator:').grid(row=1, column=0, sticky='w')
        self.sep_entry = ttk.Entry(opts_frame, textvariable=self.separator, width=6)
        self.sep_entry.grid(row=1, column=1, sticky='w', padx=(6,0))
        self.pad_chk = ttk.Checkbutton(opts_frame, text='Pad integers (001, 002, …)', variable=self.pad_integers)
        self.pad_chk.grid(row=2, column=0, sticky='w', columnspan=2)

        conflict_frame = ttk.Frame(top)
        conflict_frame.pack(side='left', padx=20, pady=8)
        ttk.Label(conflict_frame, text='If target exists:').grid(row=0, column=0, sticky='w')
        ttk.Radiobutton(conflict_frame, text='Add counter', variable=self.on_conflict, value='counter').grid(row=1, column=0, sticky='w')
        ttk.Radiobutton(conflict_frame, text='Skip', variable=self.on_conflict, value='skip').grid(row=2, column=0, sticky='w')

        # Middle: File list and actions
        mid = ttk.LabelFrame(self, text='Files')
        mid.pack(fill='both', expand=True, padx=10, pady=(0,8))

        left_btns = ttk.Frame(mid)
        left_btns.pack(side='left', fill='y', padx=8, pady=8)
        ttk.Button(left_btns, text='Add Files…', command=self.add_files).pack(fill='x')
        ttk.Button(left_btns, text='Remove Selected', command=self.remove_selected).pack(fill='x', pady=(6,0))
        ttk.Button(left_btns, text='Clear All', command=self.clear_all).pack(fill='x', pady=(6,0))
        ttk.Separator(left_btns, orient='horizontal').pack(fill='x', pady=6)
        ttk.Button(left_btns, text='Move Up', command=lambda: self.move_selection(-1)).pack(fill='x')
        ttk.Button(left_btns, text='Move Down', command=lambda: self.move_selection(1)).pack(fill='x', pady=(6,0))

        self.listbox = tk.Listbox(mid, selectmode=tk.EXTENDED)
        self.listbox.pack(side='left', fill='both', expand=True, padx=(0,6), pady=8)
        self.listbox.bind('<<ListboxSelect>>', lambda e: None)

        right = ttk.Frame(mid)
        right.pack(side='left', fill='both', expand=True, padx=8, pady=8)
        ttk.Label(right, text='Preview').pack(anchor='w')
        self.preview = tk.Text(right, height=10)
        self.preview.pack(fill='both', expand=True)

        # Bottom: Actions
        bottom = ttk.Frame(self)
        bottom.pack(fill='x', padx=10, pady=8)
        ttk.Button(bottom, text='Preview', command=self.update_preview).pack(side='left')
        ttk.Button(bottom, text='Rename Files', command=self.rename_files).pack(side='right')

        self._on_mode_change()

    # -- File list management --
    def add_files(self):
        paths = filedialog.askopenfilenames(title='Select files to rename')
        if not paths:
            return
        for p in paths:
            path = Path(p)
            if path.exists() and path.is_file():
                self.files.append(path)
                self.listbox.insert('end', str(path))
        self.update_preview()

    def remove_selected(self):
        sel = list(self.listbox.curselection())
        if not sel:
            return
        for index in reversed(sel):
            self.listbox.delete(index)
            del self.files[index]
        self.update_preview()

    def clear_all(self):
        self.listbox.delete(0, 'end')
        self.files.clear()
        self.update_preview()

    def move_selection(self, direction):
        # direction: -1 up, 1 down
        sel = list(self.listbox.curselection())
        if not sel:
            return
        if direction < 0:
            for i in sel:
                if i == 0:
                    continue
                self._swap_items(i, i-1)
            new_sel = [max(0, i-1) for i in sel]
        else:
            for i in reversed(sel):
                if i >= self.listbox.size()-1:
                    continue
                self._swap_items(i, i+1)
            new_sel = [min(self.listbox.size()-1, i+1) for i in sel]
        self.listbox.selection_clear(0, 'end')
        for i in new_sel:
            self.listbox.selection_set(i)
        self.update_preview()

    def _swap_items(self, i, j):
        # swap in listbox and files list
        tmp_text = self.listbox.get(i)
        self.listbox.delete(i)
        self.listbox.insert(i, self.listbox.get(j-1 if j>i else j))
        self.listbox.delete(j)
        self.listbox.insert(j, tmp_text)
        self.files[i], self.files[j] = self.files[j], self.files[i]

    # -- Series logic --
    def _on_mode_change(self):
        if self.series_mode.get() == 'int':
            if not self.start_value.get() or '.' in self.start_value.get():
                self.start_value.set('1')
            self.pad_chk.state(['!disabled'])
        else:
            if not self.start_value.get() or '.' not in self.start_value.get():
                self.start_value.set('1.1')
            self.pad_chk.state(['disabled'])
        self.update_preview()

    def _parse_start(self):
        mode = self.series_mode.get()
        s = self.start_value.get().strip()
        if mode == 'int':
            try:
                return int(s), None
            except ValueError:
                raise ValueError('Start value must be an integer (e.g., 1).')
        else:
            try:
                dec = Decimal(s)
            except InvalidOperation:
                raise ValueError('Start value must be a decimal number (e.g., 1.1).')
            # step based on decimal places of input, default to 0.1 if none
            if '.' in s:
                places = len(s.split('.')[-1])
            else:
                places = 1
            step = Decimal(1).scaleb(-places)
            return dec, step

    def _series_labels(self, count):
        mode = self.series_mode.get()
        if count <= 0:
            return []
        if mode == 'int':
            start, _ = self._parse_start()
            last = start + count - 1
            pad = 0
            if self.pad_integers.get():
                pad = max(len(str(start)), len(str(last)))
            labels = []
            for i in range(count):
                n = start + i
                labels.append(f"{n:0{pad}d}" if pad else str(n))
            return labels
        else:
            start, step = self._parse_start()
            s_text = self.start_value.get().strip()
            places = max(1, len(s_text.split('.')[-1]) if '.' in s_text else 1)
            q = Decimal(1).scaleb(-places)
            labels = []
            val = start
            for _ in range(count):
                # quantize to keep fixed places
                labels.append(str(val.quantize(q)))
                val = val + step
            return labels

    # -- Preview --
    def update_preview(self):
        try:
            labels = self._series_labels(len(self.files))
        except Exception as e:
            self._set_preview(str(e))
            return
        sep = self.separator.get()
        pos = self.position.get()
        include_orig = self.include_original.get()
        lines = []
        for label, path in zip(labels, self.files):
            stem = path.stem
            ext = path.suffix
            if include_orig:
                if pos == 'prefix':
                    new_stem = f"{label}{sep}{stem}" if sep else f"{label}{stem}"
                else:
                    new_stem = f"{stem}{sep}{label}" if sep else f"{stem}{label}"
            else:
                new_stem = label
            new_name = new_stem + ext
            lines.append(f"{path.name}  →  {new_name}")
        self._set_preview("\n".join(lines) if lines else 'Add files to see preview…')

    def _set_preview(self, text):
        self.preview.config(state='normal')
        self.preview.delete('1.0', 'end')
        self.preview.insert('1.0', text)
        self.preview.config(state='disabled')

    # -- Rename --
    def rename_files(self):
        if not self.files:
            messagebox.showwarning(APP_TITLE, 'Please add files to rename.')
            return
        try:
            labels = self._series_labels(len(self.files))
        except Exception as e:
            messagebox.showerror(APP_TITLE, str(e))
            return

        sep = self.separator.get()
        pos = self.position.get()
        include_orig = self.include_original.get()
        conflict = self.on_conflict.get()

        changes = []  # (old_path, new_path)
        for label, path in zip(labels, self.files):
            stem = path.stem
            ext = path.suffix
            if include_orig:
                if pos == 'prefix':
                    new_stem = f"{label}{sep}{stem}" if sep else f"{label}{stem}"
                else:
                    new_stem = f"{stem}{sep}{label}" if sep else f"{stem}{label}"
            else:
                new_stem = label
            target = path.with_name(new_stem + ext)

            if target.exists() and target != path:
                if conflict == 'skip':
                    continue
                # add counter
                counter = 1
                while True:
                    candidate = path.with_name(f"{new_stem} ({counter}){ext}")
                    if not candidate.exists() or candidate == path:
                        target = candidate
                        break
                    counter += 1
            changes.append((path, target))

        if not changes:
            messagebox.showinfo(APP_TITLE, 'Nothing to rename (all conflicted and skipped).')
            return

        # Confirm
        preview_text = "\n".join([f"{a.name} → {b.name}" for a,b in changes])
        if not messagebox.askyesno(APP_TITLE, f"Proceed to rename {len(changes)} file(s)?\n\n" + preview_text[:1000]):
            return

        # Apply
        errors = []
        for old, new in changes:
            try:
                os.rename(old, new)
            except Exception as e:
                errors.append((old, new, str(e)))

        # Log
        if changes:
            try:
                first_dir = changes[0][0].parent
                log_path = first_dir / f"rename_log_{self._timestamp()}.csv"
                with open(log_path, 'w', encoding='utf-8') as f:
                    f.write('old_path,new_path\n')
                    for old, new in changes:
                        f.write(f'"{old}","{new}"\n')
            except Exception:
                log_path = None
        else:
            log_path = None

        msg = [f"Renamed {len(changes)-len(errors)} of {len(changes)} file(s)."]
        if log_path:
            msg.append(f"Log saved to: {log_path}")
        if errors:
            msg.append("Errors:\n" + "\n".join([f"{e[0].name} → {e[1].name}: {e[2]}" for e in errors]))
        messagebox.showinfo(APP_TITLE, "\n\n".join(msg))
        self.update_preview()

    @staticmethod
    def _timestamp():
        from datetime import datetime
        return datetime.now().strftime('%Y%m%d_%H%M%S')


def main():
    app = SeriesRenamerApp()
    app.mainloop()

if __name__ == '__main__':
    main()
