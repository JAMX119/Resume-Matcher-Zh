// 文件: apps/frontend/app/dashboard/page.tsx


'use client';

import React from 'react';
import BackgroundContainer from '@/components/common/background-container'; // 背景容器组件
import JobListings from '@/components/dashboard/job-listings'; // 职位列表组件
import ResumeAnalysis from '@/components/dashboard/resume-analysis'; // 简历分析组件
import Resume from '@/components/dashboard/resume-component'; // 简历展示组件（重命名导入以匹配默认导出）
import { useResumePreview } from '@/components/common/resume_previewer_context'; // 导入简历预览上下文
// import { analyzeJobDescription } from '@/lib/api/jobs'; // 职位描述分析API（已注释）

/**
 * 分析后的职位数据接口
 */
interface AnalyzedJobData {
	title: string; // 职位标题
	company: string; // 公司名称
	location: string; // 工作地点
}

/**
 * 模拟简历数据
 */
const mockResumeData = {
	// 个人信息
	personalInfo: {
		name: '艾达·洛芙莱斯',
		title: '软件工程师 & 远见者',
		email: 'ada.lovelace@example.com',
		phone: '12345678900',
		location: '伦敦, 英国',
		website: 'analyticalengine.dev',
		linkedin: 'linkedin.com/in/adalovelace',
		github: 'github.com/adalovelace',
	},
	// 个人经历
	summary:
		'先驱计算机程序员，拥有扎实的数学和分析思维基础。以编写第一个旨在由机器执行的算法而闻名。寻求富有挑战性的机会，将分析技能应用于现代计算问题。',
	// 工作经历
	experience: [
		{
			id: 1,
			title: '合作者 & 算法设计师',
			company: "查尔斯·巴贝奇的分析机项目",
			location: '伦敦, 英国',
			years: '1842 - 1843',
			description: [
				"开发了第一个公开的算法，旨在在计算机（查尔斯·巴贝奇的分析机）上实现。",
				"翻译了路易吉·梅纳布雷亚关于分析机的回忆录，添加了广泛的注释（注释G），其中包括该算法。",
				'预见了计算机超越单纯计算的潜力，设想了在音乐和艺术中的应用。',
			],
		},
	],
	// 教育经历
	education: [
		{
			id: 1,
			institution: '自学 & 私人辅导',
			degree: '数学与科学',
			years: '19世纪初期',
			description:
				'在奥古斯塔斯·德·摩根等著名数学家的辅导下，广泛学习数学和科学。',
		},
		// 如需添加更多教育经历，请在此处添加
	],
	// 技能
	skills: [
		'算法设计',
		'分析思维',
		'数学建模',
		'计算理论',
		'技术写作',
		'法语（翻译）',
		'符号逻辑',
	],
};

/**
 * 仪表板页面组件
 * 展示简历匹配情况和相关分析
 */
export default function DashboardPage() {
	// 使用简历预览上下文获取优化后的简历数据
	const { improvedData } = useResumePreview();
	console.log('优化后的数据:', improvedData);
	if (!improvedData) {
		return (
			<BackgroundContainer className="min-h-screen" innerClassName="bg-zinc-950">
				<div className="flex items-center justify-center h-full p-6 text-gray-400">
					未找到优化后的简历。请先在职位上传页面点击“优化”按钮。
				</div>
			</BackgroundContainer>
		);
	}

	// 解构优化后的简历数据
	const { data } = improvedData;
	const { resume_preview, new_score } = data;
	// 如果没有预览数据，则使用模拟数据
	const preview = resume_preview ?? mockResumeData;
	// 计算匹配百分比
	const newPct = Math.round(new_score * 100);

	/**
 * 处理职位上传的函数
 * @param text - 职位描述文本
 * @returns 分析后的职位数据或null
 */
	const handleJobUpload = async (text: string): Promise<AnalyzedJobData | null> => {
		void text; // 防止未使用变量警告
		alert('职位分析功能尚未实现。');
		return null;
	};


	return (
		<BackgroundContainer className="min-h-screen" innerClassName="bg-zinc-950 backdrop-blur-sm overflow-auto">
			<div className="w-full h-full overflow-auto py-8 px-4 sm:px-6 lg:px-8">
				{/* Header */}
				<div className="container mx-auto">
					<div className="mb-10">
						<h1 className="text-3xl font-semibold pb-2 text-white">
							你的{' '}
							<span className="bg-gradient-to-r from-pink-400 to-purple-400 text-transparent bg-clip-text">
								简历匹配
							</span>{' '}
							仪表板
						</h1>
						<p className="text-gray-300 text-lg">
							管理你的简历并分析其与职位描述的匹配度。
						</p>
					</div>

					{/* Grid: left = analyzer + analysis, right = resume */}
					<div className="grid grid-cols-1 md:grid-cols-3 gap-8">
						{/* Left column */}
						<div className="space-y-8">
							<section>
								<JobListings onUploadJob={handleJobUpload} />
							</section>
							<section>
								<ResumeAnalysis
									score={newPct}
									details={improvedData.data.details ?? ''}
									commentary={improvedData.data.commentary ?? ''}
									improvements={improvedData.data.improvements ?? []}
								/>
							</section>
						</div>

						{/* Right column */}
						<div className="md:col-span-2">
							<div className="bg-gray-900/70 backdrop-blur-sm p-6 rounded-lg shadow-xl h-full flex flex-col border border-gray-800/50">
								<div className="mb-6">
									<h2 className="text-2xl font-bold text-white mb-1">你的简历</h2>
									<p className="text-gray-400 text-sm">
										这是你的简历。可通过简历上传页面更新。
									</p>
								</div>
								<div className="flex-grow overflow-auto">
									<Resume resumeData={preview} />
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>
		</BackgroundContainer>
	);
}