# 参考资料

`source/gprMax/` 保存 gprMax 提交 93d2c2ba558892c6637b15e786cf7894efc9c373 中的原始文件及许可证，来源 https://github.com/gprMax/gprMax 。保留原路径。磁场入口为 solvers.py 的 update_magnetic，GPU 更新代码位于 cuda_opencl/knl_fields_updates.py。

本参考使用材料 ID、分立场数组和原位更新，边界处理与本任务周期边界不同。参考仅用于理解更新流程，正确性验证须另写独立 CPU 参考。
