'use client';

import BackgroundContainer from '@/components/common/background-container'; // 背景容器组件
import FileUpload from '@/components/common/file-upload'; // 文件上传组件

/**
 * 上传简历页面组件
 */
export default function UploadResume() {
	return (
		<BackgroundContainer innerClassName="justify-start pt-16">
			<div className="w-full max-w-md mx-auto flex flex-col items-center gap-6">
				<h1 className="text-4xl font-bold text-center text-white mb-6">
					上传你的简历
				</h1>
				<p className="text-center text-gray-300 mb-8">
					将你的简历文件拖放到下方或点击浏览。支持的格式：PDF、
					DOC、DOCX（最大2 MB）。
				</p>
					<div className="w-full"> 
					<FileUpload />
				</div>
			</div>
		</BackgroundContainer>
	);
}
