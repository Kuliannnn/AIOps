/**
 * 模型管理页面测试
 */
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import ModelPage from '@/pages/Model';
import * as ModelService from '@/services/modelService';

// Mock API服务
vi.mock('@/services/modelService');

describe('ModelPage', () => {
  beforeEach(() => {
    // Mock localStorage
    localStorage.setItem('token', 'test_token');
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('应该渲染模型列表页面', () => {
    render(<ModelPage />);
    expect(screen.getByText('模型管理')).toBeInTheDocument();
  });

  it('应该显示新建模型按钮', () => {
    render(<ModelPage />);
    expect(screen.getByText('新建模型')).toBeInTheDocument();
  });

  it('应该加载模型列表', async () => {
    const mockModels = [
      {
        id: 1,
        model_name: '测试模型1',
        model_type: 2,
        model_version: '1.0.0',
        is_public: false,
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z'
      },
      {
        id: 2,
        model_name: '测试模型2',
        model_type: 1,
        model_version: '1.0.0',
        is_public: true,
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z'
      }
    ];

    vi.spyOn(ModelService, 'getList').mockResolvedValue({
      items: mockModels,
      total: 2,
      page: 1,
      page_size: 20,
      total_pages: 1
    });

    render(<ModelPage />);

    await waitFor(() => {
      expect(screen.getByText('测试模型1')).toBeInTheDocument();
      expect(screen.getByText('测试模型2')).toBeInTheDocument();
    });
  });

  it('应该支持搜索功能', async () => {
    const mockModels = [
      {
        id: 1,
        model_name: 'BERT模型',
        model_type: 2,
        model_version: '1.0.0',
        is_public: false,
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z'
      }
    ];

    const getListSpy = vi.spyOn(ModelService, 'getList').mockResolvedValue({
      items: mockModels,
      total: 1,
      page: 1,
      page_size: 20,
      total_pages: 1
    });

    render(<ModelPage />);

    const searchInput = screen.getByPlaceholderText('搜索模型名称');
    const searchButton = screen.getByText('搜索');

    fireEvent.change(searchInput, { target: { value: 'BERT' } });
    fireEvent.click(searchButton);

    await waitFor(() => {
      expect(getListSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          keyword: 'BERT'
        })
      );
    });
  });

  it('应该支持模型类型筛选', async () => {
    const mockModels = [
      {
        id: 1,
        model_name: 'GPT模型',
        model_type: 1,
        model_version: '1.0.0',
        is_public: false,
        is_active: true,
        created_at: '2024-01-01T00:00:00Z',
        updated_at: '2024-01-01T00:00:00Z'
      }
    ];

    const getListSpy = vi.spyOn(ModelService, 'getList').mockResolvedValue({
      items: mockModels,
      total: 1,
      page: 1,
      page_size: 20,
      total_pages: 1
    });

    render(<ModelPage />);

    const selectInput = screen.getByText('模型类型');
    fireEvent.mouseDown(selectInput);

    const gptOption = await screen.findByText('GPT大模型');
    fireEvent.click(gptOption);

    await waitFor(() => {
      expect(getListSpy).toHaveBeenCalledWith(
        expect.objectContaining({
          model_type: 1
        })
      );
    });
  });

  it('应该支持刷新功能', async () => {
    const getListSpy = vi.spyOn(ModelService, 'getList').mockResolvedValue({
      items: [],
      total: 0,
      page: 1,
      page_size: 20,
      total_pages: 0
    });

    render(<ModelPage />);

    const refreshButton = screen.getByText('刷新');
    fireEvent.click(refreshButton);

    await waitFor(() => {
      expect(getListSpy).toHaveBeenCalled();
    });
  });

  it('应该显示分页信息', async () => {
    vi.spyOn(ModelService, 'getList').mockResolvedValue({
      items: [],
      total: 100,
      page: 1,
      page_size: 20,
      total_pages: 5
    });

    render(<ModelPage />);

    await waitFor(() => {
      expect(screen.getByText(/共 100 条/)).toBeInTheDocument();
    });
  });
});
