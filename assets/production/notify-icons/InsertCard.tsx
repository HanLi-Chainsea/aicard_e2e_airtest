import React from 'react';

/**
 * 推薦發送
 * 插入名片圖示
 */
interface InsertCardIconProps {
    className?: string;
}

export const InsertCardIcon: React.FC<InsertCardIconProps> = ({ className }) => (
    <svg
        className={className}
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
    >
        <path
            d="M5 9H2V3H22V9H19"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
        />
        <path
            d="M6 6L2 20.5H22L18 6H6Z"
            strokeWidth="2"
            strokeLinejoin="round"
        />
    </svg>
);
