import React, { useRef, useState } from 'react';
import { UploadCloud, FileText, X, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';

const MAX_BYTES = 5 * 1024 * 1024;

function formatBytes(bytes) {
  if (!bytes) return '0 B';
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

export default function FileDropzone({
  onFileSelected,
  uploadedResume,
  onClear,
  uploading = false,
  uploadProgress = 0,
  error = '',
}) {
  const inputRef = useRef(null);
  const [dragging, setDragging] = useState(false);
  const [localError, setLocalError] = useState('');

  const validateAndPick = (file) => {
    setLocalError('');
    if (!file) return;
    const ext = file.name.split('.').pop()?.toLowerCase();
    if (!['pdf', 'docx'].includes(ext)) {
      setLocalError(`Unsupported format ".${ext || 'unknown'}". Please upload a PDF or DOCX resume.`);
      return;
    }
    if (file.size === 0) {
      setLocalError('The selected file is empty (0 bytes). Please choose a valid resume.');
      return;
    }
    if (file.size > MAX_BYTES) {
      setLocalError('File size exceeds the 5 MB limit. Please upload a smaller PDF or DOCX.');
      return;
    }
    onFileSelected(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    const file = e.dataTransfer.files?.[0];
    validateAndPick(file);
  };

  const activeError = localError || error;

  return (
    <div className="space-y-3">
      {!uploadedResume ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={handleDrop}
          onClick={() => !uploading && inputRef.current?.click()}
          className={`relative flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition-all ${
            dragging
              ? 'border-brand-purple bg-brand-lightPurple/60'
              : 'border-slate-300 bg-slate-50/70 hover:border-navy-400 hover:bg-slate-50'
          }`}
        >
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            className="hidden"
            onChange={(e) => validateAndPick(e.target.files?.[0])}
          />
          <div className="mb-3 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-navy-800 to-brand-purple text-white shadow-sm">
            <UploadCloud className="h-7 w-7" />
          </div>
          <p className="text-sm font-semibold text-navy-900">
            Drag and drop your resume here, or <span className="text-brand-purple underline">browse files</span>
          </p>
          <p className="mt-1 text-xs text-slate-500">Supports PDF and DOCX up to 5 MB</p>

          {uploading && (
            <div className="mt-5 w-full max-w-xs">
              <div className="mb-1 flex justify-between text-xs font-medium text-navy-700">
                <span>Uploading &amp; parsing resume...</span>
                <span>{uploadProgress}%</span>
              </div>
              <div className="h-2 w-full overflow-hidden rounded-full bg-slate-200">
                <div
                  className="h-full rounded-full bg-gradient-to-r from-navy-700 to-brand-purple transition-all duration-300"
                  style={{ width: `${Math.max(12, uploadProgress)}%` }}
                />
              </div>
            </div>
          )}
        </div>
      ) : (
        <div className="flex flex-col justify-between gap-4 rounded-2xl border border-emerald-200 bg-emerald-50/50 p-4 sm:flex-row sm:items-center">
          <div className="flex items-center gap-3.5">
            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-emerald-100 text-emerald-700">
              <FileText className="h-5 w-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <p className="text-sm font-semibold text-navy-900">{uploadedResume.filename}</p>
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
              </div>
              <p className="text-xs text-slate-600">
                {formatBytes(uploadedResume.file_size)} • {uploadedResume.file_type?.toUpperCase()} • Version{' '}
                {uploadedResume.version_number}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <input
              ref={inputRef}
              type="file"
              accept=".pdf,.docx"
              className="hidden"
              onChange={(e) => validateAndPick(e.target.files?.[0])}
            />
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-navy-800 hover:bg-slate-50"
            >
              <RefreshCw className="h-3.5 w-3.5" /> Replace
            </button>
            {onClear && (
              <button
                type="button"
                onClick={onClear}
                className="inline-flex items-center gap-1 rounded-lg border border-rose-200 bg-white px-3 py-1.5 text-xs font-semibold text-rose-600 hover:bg-rose-50"
              >
                <X className="h-3.5 w-3.5" /> Remove
              </button>
            )}
          </div>
        </div>
      )}

      {activeError && (
        <div className="flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-xs font-medium text-rose-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{activeError}</span>
        </div>
      )}
    </div>
  );
}
