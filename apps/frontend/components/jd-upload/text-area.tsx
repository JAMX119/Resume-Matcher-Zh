'use client';

import React, { useState, useCallback } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { useResumePreview } from '@/components/common/resume_previewer_context';
import { uploadJobDescriptions, improveResume } from '@/lib/api/resume';

// 提交状态类型定义
 type SubmissionStatus = 'idle' | 'submitting' | 'success' | 'error';
// 优化状态类型定义
 type ImprovementStatus = 'idle' | 'improving' | 'error';

/**
 * 职位描述上传文本区域组件
 * 用于接收用户输入的职位描述并提交给服务器
 */
export default function JobDescriptionUploadTextArea() {
	// 职位描述文本状态
	const [text, setText] = useState('');
	// 提示消息状态
	const [flash, setFlash] = useState<{ type: 'error' | 'success'; message: string } | null>(null);
	// 提交状态
	const [submissionStatus, setSubmissionStatus] = useState<SubmissionStatus>('idle');
	// 优化状态
	const [improvementStatus, setImprovementStatus] = useState<ImprovementStatus>('idle');
	// 职位ID
	const [jobId, setJobId] = useState<string | null>(null);

	// 获取简历预览上下文
	const { setImprovedData } = useResumePreview();
	// 获取URL中的简历ID参数
	const resumeId = useSearchParams().get('resume_id')!;
	// 路由对象
	const router = useRouter();

	/**
	 * 处理文本框内容变化
	 */
	const handleChange = useCallback(
		(e: React.ChangeEvent<HTMLTextAreaElement>) => {
			setText(e.target.value);
			setFlash(null);
			if (submissionStatus !== 'idle') setSubmissionStatus('idle');
		},
		[submissionStatus]
	);

	/**
	 * 处理表单提交
	 */
	const handleUpload = useCallback(
		async (e: React.FormEvent) => {
			e.preventDefault();
			const trimmed = text.trim();
			// 验证职位描述不为空
			if (!trimmed) {
				setFlash({ type: 'error', message: '职位描述不能为空。' });
				return;
			}
			// 验证简历ID存在
			if (!resumeId) {
				setFlash({ type: 'error', message: '缺少简历ID。' });
				return;
			}

			// 设置提交状态为提交中
			setSubmissionStatus('submitting');
			try {
				// 上传职位描述
				const id = await uploadJobDescriptions([trimmed], resumeId);
				setJobId(id);
				setSubmissionStatus('success');
				setFlash({ type: 'success', message: '职位描述提交成功！' });
			} catch (err) {
				console.error(err);
				setSubmissionStatus('error');
				setFlash({ type: 'error', message: (err as Error).message });
			}
		},
		[text, resumeId]
	);

	/**
	 * 处理简历优化
	 */
	const handleImprove = useCallback(async () => {
		if (!jobId) return;

			setImprovementStatus('improving');
			try {
				// 请求简历优化
				const preview = await improveResume(resumeId, jobId);
				setImprovedData(preview);
				// 跳转到仪表板
				router.push('/dashboard');
			} catch (err) {
				console.error(err);
				setImprovementStatus('error');
				setFlash({ type: 'error', message: (err as Error).message });
			}
		}, [resumeId, jobId, setImprovedData, router]);

	// 确定"下一步"按钮是否禁用
	const isNextDisabled = text.trim() === '' || submissionStatus === 'submitting';

	return (
		<form onSubmit={handleUpload} className="p-4 mx-auto w-full max-w-xl">
			{/* 提示消息 */}
			{flash && (
				<div
					className={`p-3 mb-4 text-sm rounded-md ${flash.type === 'error'
						? 'bg-red-50 border border-red-200 text-red-800 dark:bg-red-900/20 dark:border-red-800/30 dark:text-red-300'
						: 'bg-green-50 border border-green-200 text-green-800 dark:bg-green-900/20 dark:border-green-800/30 dark:text-green-300'
						}`}
					role="alert"
				>
					<p>{flash.message}</p>
				</div>
			)}

			{/* 职位描述输入框 */}
			<div className="mb-6 relative">
				<label
					htmlFor="jobDescription"
					className="bg-zinc-950/80 text-white absolute start-1 top-0 z-10 block -translate-y-1/2 px-2 text-xs font-medium group-has-disabled:opacity-50"
				>
					职位描述 <span className="text-red-500">*</span>
				</label>
				<Textarea
					id="jobDescription"
					rows={15}
					value={text}
					onChange={handleChange}
					required
					aria-required="true"
					placeholder="请在此粘贴职位描述..."
					className="w-full bg-gray-800/30 focus:ring-1 border rounded-md dark:border-gray-600 focus:border-blue-500 focus:ring-blue-500/50 border-gray-300 min-h-[300px]"
				/>
			</div>

			{/* 提交按钮 */}
			<div className="flex justify-end pt-4">
				<Button
					type="submit"
					disabled={isNextDisabled}
					aria-disabled={isNextDisabled}
					className={`font-semibold py-2 px-6 rounded flex items-center justify-center min-w-[90px] transition-all duration-200 ease-in-out ${isNextDisabled
						? 'bg-gray-400 dark:bg-gray-600 text-gray-600 dark:text-gray-400 cursor-not-allowed'
						: 'bg-blue-600 hover:bg-blue-700 text-white dark:bg-blue-500 dark:hover:bg-blue-600'
						}`}
				>
					{submissionStatus === 'submitting' ? (
						<>
							<svg
								className="animate-spin -ml-1 mr-2 h-4 w-4 text-white"
								xmlns="http://www.w3.org/2000/svg"
								fill="none"
								viewBox="0 0 24 24"
								aria-hidden="true"
							>
								<circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
								<path
									className="opacity-75"
									fill="currentColor"
									d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
								/>
							</svg>
							<span>提交中...</span>
						</>
					) : submissionStatus === 'success' ? (
						<span>已提交！</span>
					) : (
						<span>下一步</span>
					)}
				</Button>
			</div>

			{/* 优化按钮 */}
			{submissionStatus === 'success' && jobId && (
				<div className="flex justify-end mt-2">
					<Button
						onClick={handleImprove}
						disabled={improvementStatus === 'improving'}
						className="font-semibold py-2 px-6 rounded min-w-[90px] bg-green-600 hover:bg-green-700 text-white"
					>
						{improvementStatus === 'improving' ? '优化中...' : '优化简历'}
					</Button>
				</div>
			)}
		</form>
	);
}