% HBE-SmartCar PID 속도 제어: MATLAB에서 같은 그래프 다시 그리기
% data/trials 폴더의 CSV(trial14..., trial15...)를 사용합니다.
clear; clc; close all;
base = fileparts(fileparts(mfilename('fullpath')));
f14 = dir(fullfile(base,'data','trials','trial14_*.csv'));
f15 = dir(fullfile(base,'data','trials','trial15_*.csv'));
A = readtable(fullfile(f14.folder,f14.name));
B = readtable(fullfile(f15.folder,f15.name));
figure('Color','w','Position',[100 100 800 420]); hold on; grid on; box on;
fill([0 5.1 5.1 0],[57 57 63 63],[0.9 0.9 0.9],'EdgeColor','none','DisplayName','비교 기준 ±5% (57-63 RPM)');
plot([0 5.1],[60 60],'k--','LineWidth',1.3,'DisplayName','목표 60 RPM');
plot(A.time_s, A.rpm_avg,'-o','Color',[0.145 0.490 0.878],'MarkerSize',3,'LineWidth',1.6,'DisplayName','평지·미적재 (T14)');
plot(B.time_s, B.rpm_avg,'-s','Color',[0.957 0.447 0.188],'MarkerSize',3,'LineWidth',1.6,'DisplayName','평지·적재 (T15)');
xlim([0 5.1]); ylim([0 70]); xlabel('시간 [s]'); ylabel('속도 [RPM] (엔코더 환산, 좌우 평균)');
title('같은 이득에서의 하중 영향 | Kp=0.25, Ki=0.000025, Kd=1.25');
legend('Location','southeast');
w = A.time_s>=3.0 & A.time_s<=5.0;
fprintf('T14 3-5 s 평균 %.2f RPM (%.4f m/s), T15 %.2f RPM (%.4f m/s)\n', ...
  mean(A.rpm_avg(w)), mean(A.mps_avg_encoder(w)), mean(B.rpm_avg(w)), mean(B.mps_avg_encoder(w)));
