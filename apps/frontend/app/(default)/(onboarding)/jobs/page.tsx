// 导入职位描述上传文本区域组件
import JobDescriptionUploadTextArea from '@/components/jd-upload/text-area';
// 导入背景容器组件
import BackgroundContainer from '@/components/common/background-container';
// 导入 React 的 Suspense 组件，用于代码分割和懒加载
import { Suspense } from 'react';

/**
 * 职位描述提供页面组件
 * 
 * 此页面用于引导用户提供职位描述，用户可以粘贴最多三个职位描述，
 * 系统将使用这些描述与用户的简历进行比较，找出最佳匹配。
 */
const ProvideJobDescriptionsPage = () => {
	return (
		<BackgroundContainer>
			<div className="flex flex-col items-center justify-center max-w-7xl">
				<h1 className="text-6xl font-bold text-center mb-12 text-white">
					提供职位描述
				</h1>
				<p className="text-center text-gray-300 text-xl mb-8 max-w-xl mx-auto">
					请在下方粘贴最多三个职位描述。我们将使用这些描述与您的简历进行比较，找出最佳匹配。
				</p>
				<Suspense fallback={<div>加载输入框中...</div>}>
					<JobDescriptionUploadTextArea />
				</Suspense>
			</div>
		</BackgroundContainer>
	);
};

export default ProvideJobDescriptionsPage;
